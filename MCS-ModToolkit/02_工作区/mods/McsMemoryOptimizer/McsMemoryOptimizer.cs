using System;
using System.Collections;
using System.Diagnostics;
using System.Reflection;
using System.Runtime.InteropServices;
using BepInEx;
using BepInEx.Configuration;
using BepInEx.Logging;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace MCS.MemoryOptimizer
{
    /// <summary>
    /// 觅长生定时内存优化。只回收托管堆并裁剪当前进程工作集，不结束进程、
    /// 不修改存档、不安装 Harmony 补丁，也不持有任何游戏对象缓存。
    /// </summary>
    [BepInPlugin(PluginGuid, PluginName, PluginVersion)]
    public class McsMemoryOptimizer : BaseUnityPlugin
    {
        public const string PluginGuid = "mcs.memoryoptimizer";
        public const string PluginName = "觅长生内存优化";
        public const string PluginVersion = "1.1.0.0";

        private static readonly ManualLogSource Log = Logger.CreateLogSource(PluginName);

        private bool autoCleanEnabled;
        private int cleanIntervalSeconds;
        private int minimumWorkingSetMb;
        private int systemMemoryThresholdPercent;
        private bool skipDuringBattle;
        private bool logResults;
        private Coroutine cleanRoutine;
        private float nextCleanTime;

        private void Awake()
        {
            // 每个字段先写安全默认值；配置损坏或类型不匹配时仍能正常启动。
            autoCleanEnabled = true;
            BindConfig<bool>("Memory", "EnableAutoClean", ref autoCleanEnabled, true,
                "启用后按间隔执行 GC + EmptyWorkingSet。只影响觅长生进程。");
            cleanIntervalSeconds = 300;
            BindConfig<int>("Memory", "CleanIntervalSeconds", ref cleanIntervalSeconds, 300,
                "自动清理间隔（秒），最小 60。建议 300-900，过于频繁会重复换页。");
            minimumWorkingSetMb = 512;
            BindConfig<int>("Memory", "MinimumWorkingSetMB", ref minimumWorkingSetMb, 512,
                "进程工作集低于此 MB 数时跳过；0 表示不按工作集跳过。");
            systemMemoryThresholdPercent = 0;
            BindConfig<int>("Memory", "SystemMemoryThresholdPercent", ref systemMemoryThresholdPercent, 0,
                "系统内存占用达到此百分比才清理；0 表示每轮都检查。");
            skipDuringBattle = true;
            BindConfig<bool>("Memory", "SkipDuringBattle", ref skipDuringBattle, true,
                "战斗/斗法/擂台/突破场景跳过，避免战斗中出现换页卡顿。");
            logResults = true;
            BindConfig<bool>("Memory", "LogCleanResults", ref logResults, true,
                "每次实际清理输出一行结果；失败也会输出，便于排查权限问题。");

            cleanIntervalSeconds = Math.Max(60, cleanIntervalSeconds);
            minimumWorkingSetMb = Math.Max(0, minimumWorkingSetMb);
            systemMemoryThresholdPercent = Clamp(systemMemoryThresholdPercent, 0, 100);
            try { Config.Save(); }
            catch (Exception ex) { Log.LogDebug("配置保存失败，继续使用当前值：" + ex.Message); }

            nextCleanTime = Time.realtimeSinceStartup + cleanIntervalSeconds;
            if (autoCleanEnabled)
                cleanRoutine = StartCoroutine(CleanLoop());

            Log.LogInfo(string.Format(
                "[{0}] v{1} 已加载：自动清理={2}，间隔={3}s，最低工作集={4}MB，系统阈值={5}%，战斗跳过={6}。",
                PluginName, PluginVersion, autoCleanEnabled, cleanIntervalSeconds,
                minimumWorkingSetMb, systemMemoryThresholdPercent, skipDuringBattle));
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
                // ConfigEntry<T>.SettingChanged 的 sender 是 ConfigFile，不能按 ConfigEntry<T> 转换。
                SettingChangedEventArgs eventArgs = e as SettingChangedEventArgs;
                ConfigEntryBase changed = eventArgs == null ? null : eventArgs.ChangedSetting;
                if (changed == null || changed.Definition.Section != "Memory") return;
                object value = changed.BoxedValue;

                bool boolValue;
                int intValue;
                if (value is bool)
                {
                    boolValue = (bool)value;
                    if (changed.Definition.Key == "EnableAutoClean") autoCleanEnabled = boolValue;
                    else if (changed.Definition.Key == "SkipDuringBattle") skipDuringBattle = boolValue;
                    else if (changed.Definition.Key == "LogCleanResults") logResults = boolValue;
                }
                else if (value is int)
                {
                    intValue = (int)value;
                    if (changed.Definition.Key == "CleanIntervalSeconds")
                        cleanIntervalSeconds = Math.Max(60, intValue);
                    else if (changed.Definition.Key == "MinimumWorkingSetMB")
                        minimumWorkingSetMb = Math.Max(0, intValue);
                    else if (changed.Definition.Key == "SystemMemoryThresholdPercent")
                        systemMemoryThresholdPercent = Clamp(intValue, 0, 100);
                }

                nextCleanTime = Time.realtimeSinceStartup + cleanIntervalSeconds;
                if (autoCleanEnabled && cleanRoutine == null)
                    cleanRoutine = StartCoroutine(CleanLoop());
                if (!autoCleanEnabled && cleanRoutine != null)
                {
                    StopCoroutine(cleanRoutine);
                    cleanRoutine = null;
                }
            }
            catch (Exception ex)
            {
                Log.LogDebug("配置热更新失败，继续使用当前安全值：" + ex.Message);
            }
        }

        private IEnumerator CleanLoop()
        {
            while (autoCleanEnabled && isActiveAndEnabled)
            {
                // 使用真实时间而不是 Time.timeScale；每半秒检查一次，使热更新间隔立即生效。
                while (autoCleanEnabled && isActiveAndEnabled &&
                       Time.realtimeSinceStartup < nextCleanTime)
                    yield return new WaitForSecondsRealtime(0.5f);
                if (!autoCleanEnabled || !isActiveAndEnabled)
                    yield break;
                TryClean("定时");
                nextCleanTime = Time.realtimeSinceStartup + cleanIntervalSeconds;
            }
            cleanRoutine = null;
        }

        private void OnDestroy()
        {
            if (cleanRoutine != null)
            {
                StopCoroutine(cleanRoutine);
                cleanRoutine = null;
            }
        }

        /// <summary>
        /// 执行一次安全清理。返回 false 表示本回合按配置主动跳过，不表示游戏出错。
        /// </summary>
        private bool TryClean(string reason)
        {
            try
            {
                if (skipDuringBattle && IsBattleScene())
                {
                    Log.LogDebug("检测到战斗/敏感场景，本轮内存清理跳过。");
                    return false;
                }

                if (minimumWorkingSetMb > 0)
                {
                    long workingSet = GetWorkingSetBytes();
                    if (workingSet < (long)minimumWorkingSetMb * 1024 * 1024)
                        return false;
                }

                if (systemMemoryThresholdPercent > 0)
                {
                    int load = GetSystemMemoryLoadPercent();
                    if (load >= 0 && load < systemMemoryThresholdPercent)
                        return false;
                }

                long before = GetWorkingSetBytes();
                Stopwatch watch = Stopwatch.StartNew();

                // 先完成托管 GC，再裁剪工作集；否则仍被引用的页马上又会换回。
                GC.Collect(GC.MaxGeneration, GCCollectionMode.Forced, true, true);
                GC.WaitForPendingFinalizers();
                GC.Collect(GC.MaxGeneration, GCCollectionMode.Forced, true, true);

                bool trimmed = EmptyCurrentWorkingSet();
                watch.Stop();
                long after = GetWorkingSetBytes();

                if (!trimmed)
                {
                    if (logResults)
                        Log.LogWarning(string.Format(
                            "[{0}] {1}清理：GC 完成，但 EmptyWorkingSet 失败（WinError={2}）。",
                            PluginName, reason, Marshal.GetLastWin32Error()));
                    return false;
                }

                if (logResults)
                    Log.LogInfo(string.Format(
                        "[{0}] {1}清理完成：工作集 {2:F1} MB -> {3:F1} MB，耗时 {4:F1} ms。",
                        PluginName, reason, before / 1048576.0, after / 1048576.0,
                        watch.Elapsed.TotalMilliseconds));
                return true;
            }
            catch (Exception ex)
            // 清理失败绝不能影响游戏主循环。
            {
                if (logResults)
                    Log.LogWarning(string.Format("[{0}] {1}清理失败，已忽略：{2}",
                        PluginName, reason, ex.Message));
                return false;
            }
        }

        private static bool IsBattleScene()
        {
            try
            {
                Assembly gameAssembly = Assembly.Load("Assembly-CSharp");
                Type roundManager = gameAssembly.GetType("RoundManager");
                if (roundManager != null)
                {
                    FieldInfo instance = roundManager.GetField("instance",
                        BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static);
                    if (instance != null && instance.GetValue(null) != null)
                        return true;
                }

                // 即使 RoundManager 尚未创建，也不要在这些场景里强制换页。
                string scene = SceneManager.GetActiveScene().name;
                if (string.IsNullOrEmpty(scene))
                    return false;
                scene = scene.ToLowerInvariant();
                return scene.Contains("fight") || scene.Contains("battle") ||
                       scene.Contains("斗法") || scene.Contains("擂台") || scene.Contains("突破");
            }
            catch
            {
                // 游戏类型不存在时按场景名降级判断，不阻止启动。
                string scene = SceneManager.GetActiveScene().name;
                return !string.IsNullOrEmpty(scene) &&
                       (scene.ToLowerInvariant().Contains("fight") ||
                        scene.ToLowerInvariant().Contains("battle") ||
                        scene.Contains("斗法") || scene.Contains("擂台") || scene.Contains("突破"));
            }
        }

        private static long GetWorkingSetBytes()
        {
            using (Process process = Process.GetCurrentProcess())
                return process.WorkingSet64;
        }

        private static int Clamp(int value, int minimum, int maximum)
        {
            return value < minimum ? minimum : (value > maximum ? maximum : value);
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct MemoryStatusEx
        {
            public uint dwLength;
            public uint dwMemoryLoad;
            public ulong ullTotalPhys;
            public ulong ullAvailPhys;
            public ulong ullTotalPageFile;
            public ulong ullAvailPageFile;
            public ulong ullTotalVirtual;
            public ulong ullAvailVirtual;
            public ulong ullAvailExtendedVirtual;
        }

        [DllImport("kernel32.dll", SetLastError = true)]
        [return: MarshalAs(UnmanagedType.Bool)]
        private static extern bool GlobalMemoryStatusEx(ref MemoryStatusEx lpBuffer);

        [DllImport("psapi.dll", SetLastError = true)]
        [return: MarshalAs(UnmanagedType.Bool)]
        private static extern bool EmptyWorkingSet(IntPtr hProcess);

        [DllImport("kernel32.dll")]
        private static extern IntPtr GetCurrentProcess();

        private static bool EmptyCurrentWorkingSet()
        {
            return EmptyWorkingSet(GetCurrentProcess());
        }

        private static int GetSystemMemoryLoadPercent()
        {
            MemoryStatusEx status = new MemoryStatusEx();
            status.dwLength = (uint)Marshal.SizeOf(typeof(MemoryStatusEx));
            try
            {
                return GlobalMemoryStatusEx(ref status) ? (int)status.dwMemoryLoad : -1;
            }
            catch
            {
                return -1;
            }
        }
    }
}
