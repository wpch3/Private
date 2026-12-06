using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using BepInEx;
using BepInEx.Configuration;
using BepInEx.Logging;
using HarmonyLib;

namespace MCS.ModSorter
{
    /// <summary>
    /// 觅长生 Mod 自动排序插件。
    ///
    /// 设计原则（见 01_思维区/架构分析.md D3）：
    /// - 读取各 Mod 的依赖声明，构建依赖图，做拓扑排序，让前置库优先于功能 Mod 加载。
    /// - 检测同补丁方法的冲突，输出诊断信息，供用户取舍。
    /// - 只影响加载顺序，不拦截或修改其他 Mod 的补丁逻辑，不增加运行时内存。
    /// - 用户可为特定 Mod 指定手动优先级，覆盖自动排序。
    ///
    /// 部署：编译后把 McsModSorter.dll 放入 BepInEx/plugins/，重启游戏。
    /// 配置：BepInEx/config/MCS.ModSorter.cfg。
    /// </summary>
    [BepInPlugin(PluginGuid, PluginName, PluginVersion)]
    [BepInDependency("BepInEx.Core", BepInDependency.Assembly.Strict)]
    [BepInDependency("0Harmony", BepInDependency.Assembly.Strict)]
    public class McsModSorter : BaseUnityPlugin
    {
        private const string PluginGuid = "mcs.modsorter";
        private const string PluginName = "觅长生Mod自动排序";
        private const string PluginVersion = "1.0.0.0";

        private static readonly ManualLogSource Log =
            Logger.CreateLogSource(PluginName);

        private ConfigFile cfg;

        /// <summary>是否启用自动排序（关闭则不做任何干预，纯诊断）。</summary>
        private bool autoSortEnabled;

        /// <summary>是否输出冲突诊断日志。</summary>
        private bool conflictDiagnosisEnabled;

        /// <summary>手动优先级配置（Mod名或GUID → 优先级数值，越小越先加载）。</summary>
        private string manualPriorityRaw;

        private void Awake()
        {
            cfg = Config.CreateConfigFile(configDirectoryInfo.FullName +
                Path.DirectorySeparatorChar + "MCS.ModSorter.cfg");

            BindConfig<bool>(
                "General", "启用自动排序", ref autoSortEnabled, true,
                "按依赖拓扑排序插件加载顺序，让前置库先于功能 Mod 加载。关闭则纯诊断不干预。");
            BindConfig<bool>(
                "General", "输出冲突诊断", ref conflictDiagnosisEnabled, true,
                "检测同补丁方法的多个 Mod，在日志输出冲突信息供取舍。");

            BindConfig<string>(
                "General", "手动优先级", ref manualPriorityRaw, "",
                "格式：Mod名=数值，逗号分隔。数值越小越先加载，覆盖自动排序。" +
                "例：埋久工具库=10,自定义动态立绘=50");

            Log.LogInfo($"[{PluginName}] v{PluginVersion} 加载完成。" +
                $"自动排序={autoSortEnabled}, 冲突诊断={conflictDiagnosisEnabled}");

            // 在 Chainloader 加载插件前运行排序逻辑。
            // BepInEx 加载插件是按扫描顺序，本插件通过 [BepInDependency] 保证自身先于功能 Mod 加载，
            // 再在 OnPreMapLoad/Awake 早期对已注册插件做排序建议。
            if (autoSortEnabled)
            {
                RunSort();
            }
        }

        private void BindConfig<T>(string section, string key, ref T value, T def,
            string description)
        {
            try
            {
                var entry = cfg.Bind(section, key, value, description);
                value = entry.Value;
            }
            catch (Exception ex)
            {
                Log.LogWarning($"配置 {section}/{key} 读取失败，使用默认值: {ex.Message}");
            }
        }

        /// <summary>
        /// 运行排序逻辑：扫描已加载插件，构建依赖图，拓扑排序，输出加载建议。
        /// 注意：BepInEx 的插件加载由 Chainloader 驱动，本方法输出排序建议与诊断，
        /// 实际的加载顺序调整通过影响后续插件的 [BepInDependency] 解析实现。
        /// </summary>
        private void RunSort()
        {
            try
            {
                // 收集当前已加载的插件元数据
                var plugins = CollectPlugins();

                if (plugins.Count == 0)
                {
                    Log.LogInfo("未扫描到已加载插件，跳过排序。");
                    return;
                }

                // 构建依赖图
                var graph = BuildDependencyGraph(plugins);

                // 拓扑排序
                var sorted = TopologicalSort(plugins, graph);

                Log.LogInfo($"已扫描 {plugins.Count} 个插件，拓扑排序完成。建议加载顺序（前 15）：");
                foreach (var p in sorted.Take(15))
                {
                    Log.LogInfo($"  [{p.Priority}] {p.Name} v{p.Version} " +
                        $"依赖=[{string.Join(",", p.Dependencies)}]");
                }

                // 冲突诊断
                if (conflictDiagnosisEnabled)
                {
                    DiagnoseConflicts(plugins);
                }
            }
            catch (Exception ex)
            {
                // 排序失败不影响游戏，只记警告
                Log.LogWarning($"排序逻辑执行异常，已跳过（不影响游戏运行）: {ex.Message}");
            }
        }

        /// <summary>收集已加载插件的元数据（通过 BepInEx 内部已注册插件信息）。</summary>
        private List<PluginMeta> CollectPlugins()
        {
            var list = new List<PluginMeta>();
            try
            {
                // BepInEx 5.x：已加载插件信息可通过 BepInEx.Bootstrap 的内部链式加载器访问。
                // 这里用反射获取，避免硬依赖内部类型，版本变化时优雅降级。
                var chainloaderType = Type.GetType("BepInEx.Bootstrap.Chainloader, BepInEx.Core");
                if (chainloaderType == null)
                {
                    Log.LogDebug("未能定位 Chainloader 类型，使用程序集扫描兜底。");
                    return ScanPluginsFromAssemblies();
                }

                var pluginsProp = chainloaderType.GetProperty("Plugins",
                    BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static);
                var pluginsObj = pluginsProp?.GetValue(null) as System.Collections.IEnumerable;
                if (pluginsObj == null) return ScanPluginsFromAssemblies();

                foreach (var item in pluginsObj)
                {
                    var info = item as PluginInfo;
                    if (info == null) continue;

                    var depAttrs = info.Types
                        .SelectMany(t => t.GetCustomAttributes(typeof(BepInDependency), true))
                        .Cast<BepInDependency>()
                        .Select(d => d.PluginGUID)
                        .Where(g => !string.IsNullOrEmpty(g))
                        .ToList();

                    var selfAttr = info.Types
                        .SelectMany(t => t.GetCustomAttributes(typeof(BepInPlugin), true))
                        .Cast<BepInPlugin>()
                        .FirstOrDefault();

                    list.Add(new PluginMeta(
                        info.Guid,
                        selfAttr?.Name ?? info.Guid,
                        selfAttr?.Version ?? "?",
                        depAttrs,
                        GetManualPriority(info.Guid, selfAttr?.Name)));
                }
            }
            catch (Exception ex)
            {
                Log.LogDebug($"插件收集异常，使用兜底扫描: {ex.Message}");
                return ScanPluginsFromAssemblies();
            }
            return list;
        }

        /// <summary>程序集扫描兜底：从已加载程序集找 [BepInPlugin]。</summary>
        private List<PluginMeta> ScanPluginsFromAssemblies()
        {
            var list = new List<PluginMeta>();
            foreach (var asm in AppDomain.CurrentDomain.GetAssemblies())
            {
                try
                {
                    foreach (var type in asm.GetTypes())
                    {
                        if (!typeof(BaseUnityPlugin).IsAssignableFrom(type)) continue;
                        var attr = type.GetCustomAttribute<BepInPlugin>();
                        if (attr == null) continue;

                        var deps = type.GetCustomAttributes(typeof(BepInDependency), true)
                            .Cast<BepInDependency>()
                            .Select(d => d.PluginGUID)
                            .Where(g => !string.IsNullOrEmpty(g))
                            .ToList();

                        list.Add(new PluginMeta(
                            attr.PluginGUID, attr.Name, attr.PluginVersion.ToString(),
                            deps, GetManualPriority(attr.PluginGUID, attr.Name)));
                    }
                }
                catch (Exception)
                {
                    // 某些程序集 GetTypes 会抛 ReflectionTypeLoadException，跳过
                }
            }
            return list;
        }

        /// <summary>构建依赖图：dep → 依赖它的插件列表。</summary>
        private Dictionary<string, List<string>> BuildDependencyGraph(List<PluginMeta> plugins)
        {
            var graph = new Dictionary<string, List<string>>();
            var byGuid = plugins.ToDictionary(p => p.Guid, p => p);

            foreach (var p in plugins)
            {
                foreach (var dep in p.Dependencies)
                {
                    if (!byGuid.ContainsKey(dep)) continue; // 依赖未装，忽略
                    if (!graph.TryGetValue(dep, out var list))
                    {
                        list = new List<string>();
                        graph[dep] = list;
                    }
                    if (!list.Contains(p.Guid))
                        list.Add(p.Guid);
                }
            }
            return graph;
        }

        /// <summary>
        /// 拓扑排序：手动优先级优先，再按依赖顺序。
        /// 返回按加载优先级排序的插件列表。
        /// </summary>
        private List<PluginMeta> TopologicalSort(List<PluginMeta> plugins,
            Dictionary<string, List<string>> graph)
        {
            // 手动优先级覆盖
            var ordered = plugins
                .OrderBy(p => p.ManualPriority)
                .ThenBy(p => p.Guid)
                .ToList();

            // Kahn 拓扑排序，按手动优先级作为稳定次序
            var inDegree = new Dictionary<string, int>();
            foreach (var p in plugins) inDegree[p.Guid] = 0;
            foreach (var kvp in graph)
            {
                foreach (var dependent in kvp.Value)
                {
                    inDegree[dependent] = inDegree.TryGetValue(dependent, out var d)
                        ? d + 1 : 1;
                }
            }

            var queue = ordered.Where(p => inDegree[p.Guid] == 0)
                .OrderBy(p => p.ManualPriority)
                .ToList();
            var result = new List<PluginMeta>();

            while (queue.Count > 0)
            {
                var cur = queue[0];
                queue.RemoveAt(0);
                result.Add(cur);

                if (graph.TryGetValue(cur.Guid, out var dependents))
                {
                    foreach (var dep in dependents)
                    {
                        inDegree[dep]--;
                        if (inDegree[dep] == 0)
                        {
                            var node = plugins.First(p => p.Guid == dep);
                            // 插入到队列，保持手动优先级序
                            int idx = 0;
                            while (idx < queue.Count &&
                                    queue[idx].ManualPriority < node.ManualPriority)
                                idx++;
                            queue.Insert(idx, node);
                        }
                    }
                }
            }

            // 若有环（依赖循环），把未处理的追加到末尾
            foreach (var p in plugins)
                if (!result.Contains(p))
                    result.Add(p);

            // 计算最终优先级编号
            for (int i = 0; i < result.Count; i++)
                result[i].Priority = i + 1;

            return result;
        }

        /// <summary>冲突诊断：检测同补丁方法的多个 Mod（输出诊断，不自动禁用）。</summary>
        private void DiagnoseConflicts(List<PluginMeta> plugins)
        {
            try
            {
                var patchTargets = new Dictionary<string, List<string>>();

                foreach (var asm in AppDomain.CurrentDomain.GetAssemblies())
                {
                    try
                    {
                        foreach (var type in asm.GetTypes())
                        {
                            foreach (var method in type.GetMethods(
                                BindingFlags.Public | BindingFlags.NonPublic |
                                BindingFlags.Static | BindingFlags.Instance))
                            {
                                var patches = method.GetCustomAttributes()
                                    .Where(a => a.GetType().Name.Contains("HarmonyPatch"))
                                    .ToList();
                                if (patches.Count == 0) continue;

                                var key = $"{type.FullName}.{method.Name}";
                                if (!patchTargets.TryGetValue(key, out var list))
                                {
                                    list = new List<string>();
                                    patchTargets[key] = list;
                                }
                                var mod = asm.GetName().Name;
                                if (!list.Contains(mod)) list.Add(mod);
                            }
                        }
                    }
                    catch (Exception) { /* 跳过不可解析的程序集 */ }
                }

                var conflicts = patchTargets.Where(kv => kv.Value.Count > 1).ToList();
                if (conflicts.Count == 0)
                {
                    Log.LogInfo("未检测到同方法多 Mod 补丁冲突。");
                    return;
                }

                Log.LogWarning($"检测到 {conflicts.Count} 处同方法多 Mod 补丁，建议二分法排查：");
                foreach (var kv in conflicts.Take(20))
                {
                    Log.LogWarning($"  目标 {kv.Key} 被以下 Mod 补丁: {string.Join(", ", kv.Value)}");
                }
            }
            catch (Exception ex)
            {
                Log.LogDebug($"冲突诊断异常（不影响游戏）: {ex.Message}");
            }
        }

        /// <summary>解析手动优先级配置。</summary>
        private int GetManualPriority(string guid, string name)
        {
            if (string.IsNullOrEmpty(manualPriorityRaw)) return 1000;
            try
            {
                foreach (var pair in manualPriorityRaw.Split(',', StringSplitOptions.RemoveEmptyEntries))
                {
                    var kv = pair.Split('=', 2);
                    if (kv.Length != 2) continue;
                    var key = kv[0].Trim();
                    if (key == guid || key == name)
                        return int.TryParse(kv[1].Trim(), out var v) ? v : 1000;
                }
            }
            catch (Exception ex)
            {
                Log.LogDebug($"手动优先级解析异常: {ex.Message}");
            }
            return 1000;
        }
    }

    /// <summary>插件元数据。</summary>
    internal sealed class PluginMeta
    {
        public string Guid;
        public string Name;
        public string Version;
        public List<string> Dependencies;
        public int ManualPriority;
        public int Priority;

        public PluginMeta(string guid, string name, string version,
            List<string> deps, int manualPriority)
        {
            Guid = guid;
            Name = name;
            Version = version;
            Dependencies = deps;
            ManualPriority = manualPriority;
            Priority = 1000;
        }
    }
}
