using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using BepInEx;
using BepInEx.Configuration;
using BepInEx.Logging;
using HarmonyLib;
using UnityEngine;

namespace MCS.EquipAll
{
    /// <summary>
    /// 觅长生一键装备所有功法神通与装备插件。
    ///
    /// 设计原则（见 01_思维区/架构分析.md D4）：
    /// - 通过游戏提供的装备 API（反射调用 Avatar 的装备方法）操作，而非直接篡改存档。
    /// - 操作前备份当前装备状态，可一键还原；槽位不足时跳过而非崩溃。
    /// - 不修改存档底层结构，保证存档兼容。
    /// - 配置化模式：只装备功法 / 只装备装备 / 全部装备，热键触发。
    ///
    /// 部署：编译后把 McsEquipAll.dll 放入 BepInEx/plugins/，重启游戏。
    /// 配置：BepInEx/config/MCS.EquipAll.cfg。
    /// </summary>
    [BepInPlugin(PluginGuid, PluginName, PluginVersion)]
    [BepInDependency("BepInEx.Core", BepInDependency.Assembly.Strict)]
    [BepInDependency("0Harmony", BepInDependency.Assembly.Strict)]
    public class McsEquipAll : BaseUnityPlugin
    {
        private const string PluginGuid = "mcs.equipall";
        private const string PluginName = "觅长生一键全装备";
        private const string PluginVersion = "1.0.0.0";

        private static readonly ManualLogSource Log =
            Logger.CreateLogSource(PluginName);

        private ConfigFile cfg;

        /// <summary>热键（默认 Numpad0 小键盘0）。</summary>
        private string equipHotkey;

        /// <summary>热键（默认 Numpad9 还原）。</summary>
        private string restoreHotkey;

        /// <summary>模式：0=全部, 1=只功法神通, 2=只装备。</summary>
        private int equipMode;

        /// <summary>是否在操作前自动备份。</summary>
        private bool autoBackup;

        /// <summary>备份文件保存路径（默认 BepInEx/config）。</summary>
        private string backupDir;

        /// <summary>当前角色引用（运行时获取）。</summary>
        private object _currentAvatar;

        /// <summary>上次备份的装备状态。</summary>
        private string _lastBackup;

        private void Awake()
        {
            cfg = Config.CreateConfigFile(configDirectoryInfo.FullName +
                Path.DirectorySeparatorChar + "MCS.EquipAll.cfg");

            BindConfig<string>(
                "General", "装备热键", ref equipHotkey, "Numpad0",
                "触发一键装备所有功法/神通/装备的热键。");
            BindConfig<string>(
                "General", "还原热键", ref restoreHotkey, "Numpad9",
                "从上次备份还原装备的热键。");
            BindConfig<int>(
                "General", "装备模式", ref equipMode, 0,
                "0=全部装备, 1=只装备功法神通, 2=只装备装备。");
            BindConfig<bool>(
                "General", "操作前自动备份", ref autoBackup, true,
                "执行装备前自动备份当前装备状态，便于还原。");
            BindConfig<string>(
                "General", "备份目录", ref backupDir, "",
                "备份文件保存目录，留空则用 BepInEx/config。");

            Log.LogInfo($"[{PluginName}] v{PluginVersion} 加载完成。" +
                $"装备热键={equipHotkey}, 还原热键={restoreHotkey}, 模式={equipMode}");

            // 注册热键监听
            BepInEx.UnityInput.MouseKeyEventArgs += OnInput;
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

        /// <summary>热键输入处理。</summary>
        private void OnInput(object sender, BepInEx.UnityInput.MouseKeyEventArgs args)
        {
            if (!args.Down) return;
            try
            {
                if (args.KeyCode == ToKeyCode(equipHotkey))
                {
                    EquipAll();
                    args.Use = true;
                }
                else if (args.KeyCode == ToKeyCode(restoreHotkey))
                {
                    RestoreFromBackup();
                    args.Use = true;
                }
            }
            catch (Exception ex)
            {
                Log.LogWarning($"热键处理异常: {ex.Message}");
            }
        }

        private static KeyCode ToKeyCode(string name)
        {
            if (string.IsNullOrEmpty(name)) return KeyCode.None;
            if (Enum.TryParse<KeyCode>(name, true, out var kc)) return kc;
            return KeyCode.None;
        }

        /// <summary>主入口：一键装备。</summary>
        private void EquipAll()
        {
            try
            {
                var avatar = GetCurrentAvatar();
                if (avatar == null)
                {
                    Log.LogWarning("未找到当前角色，请先进入游戏。");
                    return;
                }

                // 备份
                if (autoBackup)
                {
                    _lastBackup = BackupEquipState(avatar);
                    Log.LogInfo("已备份当前装备状态。");
                }

                int gongfaCount = 0, shentongCount = 0, equipCount = 0;

                // 装备功法与神通
                if (equipMode == 0 || equipMode == 1)
                {
                    var (f, s) = EquipGongfaShentong(avatar);
                    gongfaCount = f;
                    shentongCount = s;
                }

                // 装备装备
                if (equipMode == 0 || equipMode == 2)
                {
                    equipCount = EquipAllEquips(avatar);
                }

                Log.LogInfo($"装备完成：功法 {gongfaCount}，神通 {shentongCount}，装备 {equipCount}。");
            }
            catch (Exception ex)
            {
                Log.LogError($"装备操作异常: {ex.Message}\n{ex.StackTrace}");
            }
        }

        /// <summary>
        /// 装备所有已学会的功法与神通。
        /// 通过反射调用游戏 Avatar 的功法/神通装备方法，槽位不足时跳过。
        /// </summary>
        private (int, int) EquipGongfaShentong(object avatar)
        {
            int gongfa = 0, shentong = 0;

            // 反射获取角色的功法列表与装备槽位方法。
            // 方法名需根据反编译确认，这里用安全查找，找不到返回 0（不崩溃）。

            // 1. 获取已学会的功法列表
            var gongfaList = SafeInvoke<object>(avatar, "getLearnedGongfa",
                new object[] { }) ?? new List<object>();

            // 2. 获取功法装备槽位
            var slots = SafeInvoke<object>(avatar, "GetGongfaSlots",
                new object[] { }) ?? new List<object>();

            // 3. 遍历填充
            var equipMethod = FindMethod(avatar.GetType(),
                name => name.Contains("EquipGongfa") || name.Contains("装备功法"));
            if (equipMethod != null)
            {
                for (int i = 0; i < gongfaList.Count && i < slots.Count; i++)
                {
                    try
                    {
                        equipMethod.Invoke(avatar, new[] { gongfaList[i], slots[i] });
                        gongfa++;
                    }
                    catch (Exception ex)
                    {
                        Log.LogDebug($"功法装备第 {i} 项异常，跳过: {ex.Message}");
                    }
                }
            }

            // 神通同理
            var shentongList = SafeInvoke<object>(avatar, "getLearnedShentong",
                new object[] { }) ?? new List<object>();
            var shentongSlots = SafeInvoke<object>(avatar, "GetShentongSlots",
                new object[] { }) ?? new List<object>();
            var shentongEquip = FindMethod(avatar.GetType(),
                name => name.Contains("EquipShentong") || name.Contains("装备神通"));
            if (shentongEquip != null)
            {
                for (int i = 0; i < shentongList.Count && i < shentongSlots.Count; i++)
                {
                    try
                    {
                        shentongEquip.Invoke(avatar, new[] { shentongList[i], shentongSlots[i] });
                        shentong++;
                    }
                    catch (Exception ex)
                    {
                        Log.LogDebug($"神通装备第 {i} 项异常，跳过: {ex.Message}");
                    }
                }
            }

            return (gongfa, shentong);
        }

        /// <summary>
        /// 装备所有已拥有的装备。
        /// 遍历背包中的装备，填入装备槽位，槽位不足时跳过。
        /// </summary>
        private int EquipAllEquips(object avatar)
        {
            int count = 0;

            // 1. 获取背包中所有装备
            var equips = SafeInvoke<object>(avatar, "GetAllEquips",
                new object[] { }) ?? new List<object>();

            // 2. 获取装备槽位
            var slots = SafeInvoke<object>(avatar, "GetEquipSlots",
                new object[] { }) ?? new List<object>();

            // 3. 遍历填充
            var equipMethod = FindMethod(avatar.GetType(),
                name => name.Contains("Equip") || name.Contains("装备"));
            if (equipMethod == null)
            {
                Log.LogWarning("未找到装备方法，请确认游戏 API 名称。");
                return 0;
            }

            for (int i = 0; i < equips.Count && i < slots.Count; i++)
            {
                try
                {
                    equipMethod.Invoke(avatar, new[] { equips[i], slots[i] });
                    count++;
                }
                catch (Exception ex)
                {
                    Log.LogDebug($"装备第 {i} 项异常，跳过: {ex.Message}");
                }
            }

            return count;
        }

        /// <summary>
        /// 备份当前装备状态为 JSON 字符串。
        /// 通过反射调用各装备槽的 getter，序列化为可还原的结构。
        /// </summary>
        private string BackupEquipState(object avatar)
        {
            var snapshot = new Dictionary<string, object>();

            // 功法槽
            var gongfaSlots = SafeInvoke<object>(avatar, "GetGongfaSlots",
                new object[] { }) as System.Collections.IEnumerable;
            if (gongfaSlots != null)
            {
                var list = new List<object>();
                foreach (var s in gongfaSlots) list.Add(s);
                snapshot["Gongfa"] = list;
            }

            // 神通槽
            var shentongSlots = SafeInvoke<object>(avatar, "GetShentongSlots",
                new object[] { }) as System.Collections.IEnumerable;
            if (shentongSlots != null)
            {
                var list = new List<object>();
                foreach (var s in shentongSlots) list.Add(s);
                snapshot["Shentong"] = list;
            }

            // 装备槽
            var equipSlots = SafeInvoke<object>(avatar, "GetEquipSlots",
                new object[] { }) as System.Collections.IEnumerable;
            if (equipSlots != null)
            {
                var list = new List<object>();
                foreach (var s in equipSlots) list.Add(s);
                snapshot["Equip"] = list;
            }

            _lastBackup = Newtonsoft.Json.JsonConvert.SerializeObject(snapshot);
            return _lastBackup;
        }

        /// <summary>从备份还原装备。</summary>
        private void RestoreFromBackup()
        {
            if (string.IsNullOrEmpty(_lastBackup))
            {
                Log.LogWarning("无备份可还原。");
                return;
            }
            try
            {
                var avatar = GetCurrentAvatar();
                if (avatar == null)
                {
                    Log.LogWarning("未找到当前角色，请先进入游戏。");
                    return;
                }

                var snapshot = Newtonsoft.Json.JsonConvert.DeserializeObject<
                    Dictionary<string, List<object>>>(_lastBackup);

                // 还原各槽位（通过反射调用 setter）
                RestoreSlots(avatar, "Gongfa", snapshot);
                RestoreSlots(avatar, "Shentong", snapshot);
                RestoreSlots(avatar, "Equip", snapshot);

                Log.LogInfo("已从备份还原装备状态。");
            }
            catch (Exception ex)
            {
                Log.LogError($"还原异常: {ex.Message}\n{ex.StackTrace}");
            }
        }

        private void RestoreSlots(object avatar, string category,
            Dictionary<string, List<object>> snapshot)
        {
            if (!snapshot.TryGetValue(category, out var items) || items == null) return;

            var slots = SafeInvoke<object>(avatar,
                category == "Gongfa" ? "GetGongfaSlots" :
                category == "Shentong" ? "GetShentongSlots" : "GetEquipSlots",
                new object[] { }) as System.Collections.IEnumerable;
            if (slots == null) return;

            var slotList = new List<object>();
            foreach (var s in slots) slotList.Add(s);

            for (int i = 0; i < items.Count && i < slotList.Count; i++)
            {
                try
                {
                    // 通过反射设置槽位内容
                    var setter = FindSetter(slotList[i].GetType());
                    setter?.Invoke(slotList[i], new[] { items[i] });
                }
                catch (Exception ex)
                {
                    Log.LogDebug($"还原 {category} 第 {i} 项异常，跳过: {ex.Message}");
                }
            }
        }

        // ---- 反射安全辅助方法 ----

        /// <summary>安全调用实例方法，找不到返回 null。</summary>
        private static object SafeInvoke(object target, string methodName, object[] args)
        {
            if (target == null || string.IsNullOrEmpty(methodName)) return null;
            var method = target.GetType().GetMethod(methodName,
                BindingFlags.Public | BindingFlags.NonPublic |
                BindingFlags.Instance);
            if (method == null) return null;
            try
            {
                return method.Invoke(target, args);
            }
            catch (Exception ex)
            {
                Log.LogDebug($"调用 {methodName} 异常: {ex.Message}");
                return null;
            }
        }

        /// <summary>按方法名特征查找方法。</summary>
        private static MethodInfo FindMethod(Type type, Func<string, bool> predicate)
        {
            if (type == null) return null;
            var methods = type.GetMethods(BindingFlags.Public | BindingFlags.NonPublic |
                BindingFlags.Instance | BindingFlags.Static);
            foreach (var m in methods)
            {
                if (predicate(m.Name)) return m;
            }
            return null;
        }

        /// <summary>查找类型的属性 setter。</summary>
        private static PropertyInfo FindSetter(Type type)
        {
            if (type == null) return null;
            var props = type.GetProperties(BindingFlags.Public | BindingFlags.NonPublic |
                BindingFlags.Instance);
            foreach (var p in props)
            {
                if (p.CanWrite && p.SetMethod != null) return p;
            }
            return null;
        }

        /// <summary>获取当前角色对象（通过游戏全局单例反射获取）。</summary>
        private object GetCurrentAvatar()
        {
            if (_currentAvatar != null) return _currentAvatar;

            try
            {
                // 觅长生角色对象通常通过全局管理器获取，方法名需反编译确认。
                // 这里用常见候选名做安全查找。
                var assembly = Assembly.Load("Assembly-CSharp");

                // 尝试常见的全局角色获取方式
                foreach (var typeName in new[] {
                    "KBEngine.Avatar", "script.Avatar", "Avatar"
                })
                {
                    var type = assembly.GetType(typeName);
                    if (type == null) continue;

                    // 尝试静态字段获取当前角色
                    foreach (var field in type.GetFields(BindingFlags.Public |
                        BindingFlags.NonPublic | BindingFlags.Static))
                    {
                        var val = field.GetValue(null);
                        if (val != null && field.FieldType.Name.Contains("Avatar"))
                        {
                            _currentAvatar = val;
                            return val;
                        }
                    }
                }

                // 兜底：通过全局 GameObject 查找
                var go = GameObject.Find("Avatar");
                if (go != null)
                {
                    _currentAvatar = go.GetComponent(
                        assembly.GetType("KBEngine.Avatar") ?? typeof(object));
                }
            }
            catch (Exception ex)
            {
                Log.LogDebug($"获取当前角色异常: {ex.Message}");
            }

            return _currentAvatar;
        }

        private void OnDisable()
        {
            BepInEx.UnityInput.MouseKeyEventArgs -= OnInput;
        }
    }
}
