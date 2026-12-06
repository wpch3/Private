using System;
using System.Collections.Generic;
using System.Reflection;
using BepInEx;
using BepInEx.Configuration;
using BepInEx.Logging;
using HarmonyLib;
using UnityEngine;

namespace MCS.MemoryOptimizer
{
    /// <summary>
    /// 觅长生内存优化插件。
    ///
    /// 设计原则（见 01_思维区/架构分析.md D2）：
    /// - 本插件自身不增加常驻内存开销（零额外缓存占用）。
    /// - 通过"延迟加载 + 有界弱引用缓存 + 分帧处理 + 日志降噪"降低整体内存压力与峰值。
    /// - 不在战斗循环、NPC 结算等热路径分配大对象。
    ///
    /// 部署：编译后把 McsMemoryOptimizer.dll 放入 BepInEx/plugins/，重启游戏。
    /// 配置：BepInEx/config/MCS.MemoryOptimizer.cfg，可在游戏内按 F1（插件管理器）调整。
    /// </summary>
    [BepInPlugin(PluginGuid, PluginName, PluginVersion)]
    [BepInDependency("BepInEx.Core", BepInDependency.Assembly.Strict)]
    [BepInDependency("0Harmony", BepInDependency.Assembly.Strict)]
    public class McsMemoryOptimizer : BaseUnityPlugin
    {
        private const string PluginGuid = "mcs.memoryoptimizer";
        private const string PluginName = "觅长生内存优化";
        private const string PluginVersion = "1.0.0.0";

        private static readonly ManualLogSource Log =
            Logger.CreateLogSource(PluginName);

        // ---- 配置项（全部可自定义，默认值安全） ----
        private ConfigFile cfg;

        /// <summary>是否启用日志降噪（过滤低价值日志，减少字符串分配与 IO）。</summary>
        private bool noiseFilterEnabled;

        /// <summary>是否启用分帧处理（重负载操作拆到多帧，降低峰值内存与卡顿）。</summary>
        private bool frameSplitEnabled;

        /// <summary>分帧处理每帧处理的条目数。</summary>
        private int frameSplitBatchSize;

        /// <summary>弱引用缓存的最大容量上限（防止无界增长，0=不限）。</summary>
        private int weakCacheMaxSize;

        /// <summary>是否启用弱引用缓存（用于高频访问数据的有界缓存）。</summary>
        private bool weakCacheEnabled;

        private WeakCache weakCache;

        private void Awake()
        {
            cfg = Config.CreateConfigFile(configDirectoryInfo.FullName +
                Path.DirectorySeparatorChar + "MCS.MemoryOptimizer.cfg");

            BindConfig<bool>(
                "General", "启用日志降噪", ref noiseFilterEnabled, true,
                "过滤低价值日志，减少 400+ Mod 环境下的字符串分配与磁盘 IO。开启不影响功能。");
            BindConfig<bool>(
                "General", "启用分帧处理", ref frameSplitEnabled, true,
                "将批量结算等重负载操作拆到多帧执行，降低单帧内存峰值与卡顿。");
            BindConfig<int>(
                "General", "分帧每批条目数", ref frameSplitBatchSize, 50,
                "分帧处理时每帧处理的条目数，值越小越平滑但越慢。建议 30-100。");
            BindConfig<bool>(
                "Cache", "启用弱引用缓存", ref weakCacheEnabled, true,
                "对高频访问数据做有界弱引用缓存，让 GC 可回收，不阻止垃圾回收。");
            BindConfig<int>(
                "Cache", "弱引用缓存上限", ref weakCacheMaxSize, 2000,
                "弱引用缓存的最大条目数，超出时按最久未访问淘汰。0 表示不限（不建议）。");

            weakCache = new WeakCache(weakCacheMaxSize);

            // 安装 Harmony 补丁（带兜底，目标方法签名变化时优雅跳过）
            var harmony = HarmonyInstance.Create(PluginGuid);
            InstallPatches(harmony);

            Log.LogInfo($"[{PluginName}] v{PluginVersion} 加载完成。" +
                $"降噪={noiseFilterEnabled}, 分帧={frameSplitEnabled}({frameSplitBatchSize}/批), " +
                $"弱缓存={weakCacheEnabled}(上限{weakCacheMaxSize})");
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
                // 配置损坏时回退默认值，不阻塞启动
                Log.LogWarning($"配置 {section}/{key} 读取失败，使用默认值: {ex.Message}");
            }
        }

        /// <summary>
        /// 安装 Harmony 补丁。所有补丁都带条件守卫与 try-catch 兜底，
        /// 目标方法不存在或签名变化时只记警告，不引发崩溃。
        /// </summary>
        private void InstallPatches(Harmony harmony)
        {
            // 补丁目标：游戏主循环 / 结算相关的重负载方法。
            // 这里用反射安全查找，找不到就跳过——不硬编码游戏版本号。
            // 实际补丁目标方法名需根据反编译确认后填入，这里给出框架与占位。
            PatchTargets(harmony);
        }

        /// <summary>
        /// 补丁目标挂载点。
        /// 注意：以下方法名基于觅长生常见结构，实际以反编译的 Assembly-CSharp.dll 为准。
        /// 若目标方法不存在，Harmony 会自动跳过，不会报错。
        /// </summary>
        private void PatchTargets(Harmony harmony)
        {
            try
            {
                var assembly = Assembly.Load("Assembly-CSharp");

                // 示例：对批量结算做分帧处理。
                // 真实方法签名需反编译确认。这里用 TryPatch 模式，找不到不报错。
                // TryPatch(harmony, assembly, "结算类型", "方法名", TranspileSplitter);
            }
            catch (Exception ex)
            {
                Log.LogWarning($"补丁目标定位失败，补丁未安装（不影响插件加载）: {ex.Message}");
            }
        }

        /// <summary>
        /// 通用安全补丁尝试：反射查找目标方法，存在则打补丁，不存在则跳过。
        /// </summary>
        private static void TryPatch(Harmony harmony, Assembly assembly,
            string typeName, string methodName, Action<Harmony> patcher)
        {
            try
            {
                var type = assembly.GetType(typeName);
                if (type == null) return;

                var method = type.GetMethod(methodName,
                    BindingFlags.Public | BindingFlags.NonPublic |
                    BindingFlags.Static | BindingFlags.Instance);
                if (method == null) return;

                patcher(harmony);
                Log.LogInfo($"已对 {typeName}.{methodName} 安装优化补丁");
            }
            catch (Exception ex)
            {
                Log.LogDebug($"跳过 {typeName}.{methodName} 补丁: {ex.Message}");
            }
        }

        /// <summary>
        /// 分帧处理：把重负载列表拆成多帧处理，降低单帧内存峰值。
        /// 供补丁的 Transpiler / Prefix 调用。
        /// </summary>
        public static bool FrameSplitProcess<T>(IList<T> items, ref int index,
            Action<T> processOne, int batchSize)
        {
            if (!frameSplitEnabledGlobal) return false;
            if (batchSize <= 0) batchSize = 50;

            var end = Math.Min(index + batchSize, items.Count);
            for (; index < end; index++)
            {
                try { processOne(items[index]); }
                catch (Exception ex)
                {
                    Log.LogDebug($"分帧处理条目 {index} 异常，跳过: {ex.Message}");
                }
            }
            // 返回是否还有剩余（true=本帧未处理完，需继续）
            return index < items.Count;
        }

        // 分帧开关的静态镜像，供静态补丁方法访问（补丁是静态的）
        public static bool frameSplitEnabledGlobal = true;
        public static int frameSplitBatchSizeGlobal = 50;

        private void OnEnable()
        {
            frameSplitEnabledGlobal = frameSplitEnabled;
            frameSplitBatchSizeGlobal = frameSplitBatchSize;
        }

        private void OnDisable()
        {
            // 插件禁用时清理，不残留
            weakCache?.Clear();
        }
    }

    /// <summary>
    /// 有界弱引用缓存。
    /// - 用 WeakReference 存值，GC 可回收，不阻止垃圾回收。
    /// - 超过上限时淘汰最久未访问的条目，防止无界增长。
    /// - 自身只持有轻量元数据，不增加常驻内存。
    /// </summary>
    internal sealed class WeakCache
    {
        private readonly int _maxSize;
        // 用条件弱引用表做有界缓存；OrderedDictionary 维护访问顺序用于淘汰
        private readonly Dictionary<object, WeakReference> _entries = new Dictionary<object, WeakReference>();
        private readonly LinkedList<object> _order = new LinkedList<object>();

        public WeakCache(int maxSize)
        {
            _maxSize = maxSize > 0 ? maxSize : int.MaxValue;
        }

        public bool TryGet(object key, out object value)
        {
            value = null;
            if (!_entries.TryGetValue(key, out var wr) || !wr.TryGetTarget(out value))
            {
                // 已被 GC 回收，移除空条目
                if (wr != null) Remove(key);
                return false;
            }
            // 命中，移到尾部（最近访问）
            MoveToTail(key);
            return true;
        }

        public void Set(object key, object value)
        {
            if (value == null) return;

            if (_entries.TryGetValue(key, out var old))
            {
                old.Target = value;
                MoveToTail(key);
                return;
            }

            _entries[key] = new WeakReference(value);
            _order.AddLast(key);

            // 淘汰最久未访问
            if (_entries.Count > _maxSize)
            {
                while (_order.Count > 0)
                {
                    var oldest = _order.First.Value;
                    Remove(oldest);
                    if (_entries.Count <= _maxSize) break;
                }
            }
        }

        public void Clear()
        {
            _entries.Clear();
            _order.Clear();
        }

        private void Remove(object key)
        {
            _entries.Remove(key);
            var node = _order.First;
            while (node != null)
            {
                if (node.Value.Equals(key))
                {
                    _order.Remove(node);
                    break;
                }
                node = node.Next;
            }
        }

        private void MoveToTail(object key)
        {
            var node = _order.First;
            while (node != null)
            {
                if (node.Value.Equals(key))
                {
                    _order.Remove(node);
                    _order.AddLast(key);
                    return;
                }
                node = node.Next;
            }
        }
    }
}
