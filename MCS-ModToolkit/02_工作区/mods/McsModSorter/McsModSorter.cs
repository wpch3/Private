using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using BepInEx;
using BepInEx.Bootstrap;
using BepInEx.Configuration;
using BepInEx.Logging;
using HarmonyLib;

namespace MCS.ModSorter
{
    /// <summary>
    /// BepInEx 5 加载顺序与兼容性审计。
    /// 重要：Chainloader 已按 GUID 排序并按 [BepInDependency] 拓扑排序完成加载，
    /// DLL 文件名、插件所在目录或本插件 Awake 中的“排序”都不能改变该顺序。
    /// 因此本插件只检查依赖、版本、不兼容声明、重复 DLL 和 Harmony 补丁所有者。
    /// </summary>
    [BepInPlugin(PluginGuid, PluginName, PluginVersion)]
    public class McsModSorter : BaseUnityPlugin
    {
        public const string PluginGuid = "mcs.modsorter";
        public const string PluginName = "觅长生Mod兼容检查";
        public const string PluginVersion = "1.1.0.0";

        private static readonly ManualLogSource Log = Logger.CreateLogSource(PluginName);
        private bool auditEnabled;
        private bool checkDependencies;
        private bool checkHarmony;
        private bool checkDuplicateDlls;
        private bool writeReport;
        private string reportPath;
        private Coroutine auditRoutine;

        private void Awake()
        {
            auditEnabled = true;
            BindConfig("General", "EnableAudit", ref auditEnabled, true,
                "启动后执行一次兼容性审计；不会修改其他 Mod 或加载顺序。");
            checkDependencies = true;
            BindConfig("General", "CheckDependencies", ref checkDependencies, true,
                "检查缺失依赖、最低版本、依赖环和 BepInIncompatibility。");
            checkHarmony = true;
            BindConfig("General", "CheckHarmonyOverlap", ref checkHarmony, true,
                "按 Harmony 真正被补丁的目标方法分组，列出多个补丁所有者（风险提示，不等于必然冲突）。");
            checkDuplicateDlls = true;
            BindConfig("General", "CheckDuplicateDlls", ref checkDuplicateDlls, true,
                "检查 plugins 下同名 DLL 副本和非 ASCII 插件路径。");
            writeReport = true;
            BindConfig("General", "WriteReport", ref writeReport, true,
                "将完整报告写入配置文件目录，控制台只输出摘要。");
            reportPath = "";
            BindConfig("General", "ReportPath", ref reportPath, "",
                "报告路径；留空使用 BepInEx/config/MCS.ModSorter-audit.txt。");
            try { Config.Save(); }
            catch (Exception ex) { Log.LogDebug("配置保存失败，继续使用当前值：" + ex.Message); }

            if (auditEnabled)
                auditRoutine = StartCoroutine(AuditAfterStartup());
        }

        private void BindConfig<T>(string section, string key, ref T value, T defaultValue,
            string description)
        {
            value = defaultValue;
            try
            {
                ConfigEntry<T> entry = Config.Bind(section, key, defaultValue, description);
                value = entry.Value;
                entry.SettingChanged += OnSettingChanged;
            }
            catch (Exception ex)
            {
                Log.LogWarning(string.Format("配置 {0}/{1} 读取失败，使用默认值：{2}",
                    section, key, ex.Message));
            }
        }

        private void OnSettingChanged(object sender, EventArgs e)
        {
            try
            {
                // BepInEx 5 的事件 sender 是 ConfigFile；实际变更项在事件参数中。
                SettingChangedEventArgs eventArgs = e as SettingChangedEventArgs;
                ConfigEntryBase changed = eventArgs == null ? null : eventArgs.ChangedSetting;
                if (changed == null || changed.Definition.Section != "General") return;
                object value = changed.BoxedValue;
                if (value is bool)
                {
                    bool boolValue = (bool)value;
                    if (changed.Definition.Key == "EnableAudit") auditEnabled = boolValue;
                    else if (changed.Definition.Key == "CheckDependencies") checkDependencies = boolValue;
                    else if (changed.Definition.Key == "CheckHarmonyOverlap") checkHarmony = boolValue;
                    else if (changed.Definition.Key == "CheckDuplicateDlls") checkDuplicateDlls = boolValue;
                    else if (changed.Definition.Key == "WriteReport") writeReport = boolValue;
                }
                else if (changed.Definition.Key == "ReportPath")
                    reportPath = value == null ? "" : value.ToString();

                if (!auditEnabled && auditRoutine != null)
                {
                    StopCoroutine(auditRoutine);
                    auditRoutine = null;
                }
                else if (auditEnabled && auditRoutine == null)
                {
                    auditRoutine = StartCoroutine(AuditAfterStartup());
                }
            }
            catch (Exception ex)
            {
                Log.LogDebug("配置热更新失败：" + ex.Message);
            }
        }

        private IEnumerator AuditAfterStartup()
        {
            // Awake 发生在 Chainloader.Start 内；等一帧可确保后续插件也已实例化。
            yield return null;
            try
            {
                RunAudit();
            }
            catch (Exception ex)
            {
                Log.LogWarning("兼容性审计失败，游戏继续运行：" + ex.Message);
            }
            finally
            {
                auditRoutine = null;
            }
        }

        private void OnDestroy()
        {
            if (auditRoutine != null)
            {
                StopCoroutine(auditRoutine);
                auditRoutine = null;
            }
        }

        private void RunAudit()
        {
            List<string> errors = new List<string>();
            List<string> warnings = new List<string>();
            List<string> notes = new List<string>();
            List<PluginInfo> plugins = Chainloader.PluginInfos.Values
                .OrderBy(info => info.Metadata.GUID, StringComparer.OrdinalIgnoreCase).ToList();

            notes.Add("BepInEx 5 的加载顺序由 GUID 确定性排序和 [BepInDependency] 拓扑排序共同决定。");
            notes.Add("改 DLL 文件名、移动 plugins 子目录或使用本插件都不能改变已经完成的加载顺序。");
            notes.Add("需要可选依赖先加载时，应由 Mod 作者声明 [BepInDependency(..., SoftDependency)]。");

            if (checkDependencies)
                CheckDependencies(plugins, errors, warnings);
            if (checkDuplicateDlls)
                CheckFiles(errors, warnings);
            if (checkHarmony)
                CheckHarmony(warnings);

            List<string> report = new List<string>();
            report.Add("觅长生 BepInEx 兼容性审计");
            report.Add("生成时间：" + DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss"));
            report.Add("插件数量：" + plugins.Count);
            report.Add("");
            report.Add("=== 说明 ===");
            report.AddRange(notes);
            report.Add("");
            report.Add("=== BepInEx 已注册插件（按 GUID 展示，不代表可手动控制的加载优先级） ===");
            foreach (PluginInfo info in plugins)
            {
                report.Add(string.Format("{0} | {1} | v{2} | {3}",
                    info.Metadata.GUID, info.Metadata.Name, info.Metadata.Version,
                    string.IsNullOrEmpty(info.Location) ? "(无路径)" : info.Location));
                foreach (BepInDependency dependency in info.Dependencies)
                    report.Add(string.Format("    依赖 {0} >= {1} [{2}]",
                        dependency.DependencyGUID, dependency.MinimumVersion, dependency.Flags));
                foreach (BepInIncompatibility incompatibility in info.Incompatibilities)
                    report.Add("    不兼容 " + incompatibility.IncompatibilityGUID);
            }
            report.Add("");
            AppendSection(report, "错误", errors);
            AppendSection(report, "风险 / 警告", warnings);
            if (Chainloader.DependencyErrors.Count > 0)
                AppendSection(report, "Chainloader 已记录的依赖错误",
                    Chainloader.DependencyErrors.Select(item => item.Trim()).ToList());

            string destination = string.IsNullOrWhiteSpace(reportPath)
                ? Path.Combine(Paths.ConfigPath, "MCS.ModSorter-audit.txt")
                : reportPath;
            if (writeReport)
            {
                try
                {
                    string fullPath = Path.GetFullPath(destination);
                    Directory.CreateDirectory(Path.GetDirectoryName(fullPath));
                    File.WriteAllLines(fullPath, report);
                    Log.LogInfo(string.Format("[{0}] 审计 {1} 个插件：错误 {2}，警告 {3}；报告={4}",
                        PluginName, plugins.Count, errors.Count, warnings.Count, fullPath));
                }
                catch (Exception ex)
                {
                    Log.LogWarning("审计报告写入失败（不影响游戏）：" + ex.Message);
                }
            }
            else
            {
                Log.LogInfo(string.Format("[{0}] 审计 {1} 个插件：错误 {2}，警告 {3}",
                    PluginName, plugins.Count, errors.Count, warnings.Count));
            }

            int shown = 0;
            foreach (string message in errors.Concat(warnings))
            {
                if (shown++ >= 10) break;
                Log.LogWarning(message);
            }
            if (errors.Count == 0 && warnings.Count == 0)
                Log.LogInfo("未发现依赖缺失、重复 DLL 或多所有者补丁重叠。");
        }

        private static void AppendSection(List<string> report, string title, List<string> items)
        {
            report.Add("=== " + title + "（" + items.Count + "） ===");
            if (items.Count == 0)
                report.Add("无");
            else
                report.AddRange(items);
            report.Add("");
        }

        private static void CheckDependencies(List<PluginInfo> plugins, List<string> errors,
            List<string> warnings)
        {
            Dictionary<string, PluginInfo> byGuid = new Dictionary<string, PluginInfo>(
                StringComparer.OrdinalIgnoreCase);
            foreach (PluginInfo info in plugins)
                byGuid[info.Metadata.GUID] = info;

            foreach (PluginInfo info in plugins)
            {
                foreach (BepInDependency dependency in info.Dependencies)
                {
                    PluginInfo target;
                    if (!byGuid.TryGetValue(dependency.DependencyGUID, out target))
                    {
                        bool hard = (dependency.Flags & BepInDependency.DependencyFlags.HardDependency) != 0;
                        string message = string.Format("{0} 缺少{1}依赖 {2}",
                            info.Metadata.GUID, hard ? "必需" : "可选", dependency.DependencyGUID);
                        if (hard) errors.Add(message); else warnings.Add(message);
                        continue;
                    }
                    if (target.Metadata.Version < dependency.MinimumVersion)
                        errors.Add(string.Format("{0} 需要 {1} >= {2}，实际为 {3}",
                            info.Metadata.GUID, dependency.DependencyGUID,
                            dependency.MinimumVersion, target.Metadata.Version));
                }
                foreach (BepInIncompatibility incompatibility in info.Incompatibilities)
                {
                    if (byGuid.ContainsKey(incompatibility.IncompatibilityGUID))
                        errors.Add(string.Format("{0} 声明与 {1} 不兼容，但两者均已注册",
                            info.Metadata.GUID, incompatibility.IncompatibilityGUID));
                }
            }

            // 在已加载插件子图中检测环；缺失依赖已在上方单独报告。
            HashSet<string> visiting = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            HashSet<string> visited = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            List<string> stack = new List<string>();
            foreach (PluginInfo info in plugins)
                DetectDependencyCycle(info.Metadata.GUID, byGuid, visiting, visited, stack, errors);
        }

        private static void DetectDependencyCycle(string guid, Dictionary<string, PluginInfo> byGuid,
            HashSet<string> visiting, HashSet<string> visited, List<string> stack, List<string> errors)
        {
            if (visited.Contains(guid)) return;
            if (visiting.Contains(guid))
            {
                int start = stack.FindIndex(item => string.Equals(item, guid, StringComparison.OrdinalIgnoreCase));
                if (start >= 0)
                {
                    List<string> cycle = stack.Skip(start).ToList();
                    cycle.Add(guid);
                    errors.Add("依赖环：" + string.Join(" -> ", cycle));
                }
                return;
            }
            PluginInfo info;
            if (!byGuid.TryGetValue(guid, out info)) return;
            visiting.Add(guid);
            stack.Add(guid);
            foreach (BepInDependency dependency in info.Dependencies)
            {
                if (byGuid.ContainsKey(dependency.DependencyGUID))
                    DetectDependencyCycle(dependency.DependencyGUID, byGuid, visiting, visited,
                        stack, errors);
            }
            stack.RemoveAt(stack.Count - 1);
            visiting.Remove(guid);
            visited.Add(guid);
        }

        private static void CheckFiles(List<string> errors, List<string> warnings)
        {
            try
            {
                string root = Paths.PluginPath;
                if (!Directory.Exists(root)) return;
                List<string> dlls = Directory.GetFiles(root, "*.dll", SearchOption.AllDirectories).ToList();
                foreach (IGrouping<string, string> group in
                    dlls.GroupBy(path => Path.GetFileName(path), StringComparer.OrdinalIgnoreCase))
                {
                    if (group.Count() > 1)
                        errors.Add("同名 DLL 副本：" + group.Key + " -> " + string.Join(" | ", group));
                }
                foreach (string path in dlls)
                {
                    if (path.Any(character => character > 127))
                        warnings.Add("插件路径含非 ASCII 字符，可能触发 BepInEx/Harmony 路径问题：" + path);
                }
            }
            catch (Exception ex)
            {
                warnings.Add("DLL 文件检查未完成：" + ex.Message);
            }
        }

        private static void CheckHarmony(List<string> warnings)
        {
            try
            {
                // Harmony 2 提供全局目标枚举；按真正的 original MethodBase 分组，
                // 不再按补丁方法所在类分组，避免把同一目标的多个补丁误报成冲突。
                MethodBase[] patchedMethods = Harmony.GetAllPatchedMethods().ToArray();
                int overlapCount = 0;
                foreach (MethodBase method in patchedMethods)
                {
                    Patches patches = Harmony.GetPatchInfo(method);
                    if (patches == null) continue;
                    List<string> owners = patches.Owners.Where(owner => !string.IsNullOrEmpty(owner))
                        .Distinct(StringComparer.OrdinalIgnoreCase).OrderBy(owner => owner).ToList();
                    if (owners.Count < 2) continue;
                    overlapCount++;
                    if (overlapCount <= 200)
                        warnings.Add(string.Format("目标 {0}.{1} 有 {2} 个补丁所有者：{3}",
                            method.DeclaringType == null ? "?" : method.DeclaringType.FullName,
                            method.Name, owners.Count, string.Join(", ", owners)));
                }
                if (overlapCount > 200)
                    warnings.Add("另有 " + (overlapCount - 200) + " 处多所有者补丁重叠未逐条展开。");
            }
            catch (Exception ex)
            {
                warnings.Add("Harmony 重叠检查未完成（可能是 Harmony API 版本不同）：" + ex.Message);
            }
        }
    }
}
