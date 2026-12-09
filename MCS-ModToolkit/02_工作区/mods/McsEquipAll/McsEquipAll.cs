using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Reflection;
using System.Text;
using BepInEx;
using BepInEx.Configuration;
using BepInEx.Logging;
using Newtonsoft.Json;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace MCS.EquipAll
{
    /// <summary>
    /// 一键把已学功法、神通和背包装备填入槽位。
    /// 所有游戏 API 均通过已核对的结构反射调用：不硬编码游戏版本，不修改存档文件。
    /// 备份只包含 UUID、物品 ID、槽位和技能等级等基础数据，可跨重启还原。
    /// </summary>
    [BepInPlugin(PluginGuid, PluginName, PluginVersion)]
    public class McsEquipAll : BaseUnityPlugin
    {
        public const string PluginGuid = "mcs.equipall";
        public const string PluginName = "觅长生一键全装备";
        public const string PluginVersion = "1.1.0.0";

        private static readonly ManualLogSource Log = Logger.CreateLogSource(PluginName);
        private static readonly HashSet<int> EquipmentTypes = new HashSet<int> { 0, 1, 2, 9, 14 };

        private string equipHotkey;
        private string restoreHotkey;
        private int equipMode;
        private bool autoBackup;
        private string backupDirectory;
        private int backupRetention;
        private int activeSkillSlots;
        private int staticSkillSlots;
        private int skillSelectionMode;
        private bool equipSecondWeapon;
        private bool requireSameAvatar;
        private bool showActionMessages;
        private int minimumActionIntervalSeconds;

        private KeyCode equipKey;
        private KeyCode restoreKey;
        private float nextActionTime;
        private string lastAvatarWarning;
        private float lastAvatarWarningTime;
        private string latestBackupPath;
        private Assembly gameAssembly;

        private void Awake()
        {
            equipHotkey = "Numpad0";
            BindConfig("General", "EquipHotkey", ref equipHotkey, "Numpad0",
                "一键装备热键，使用 Unity KeyCode 名称，例如 F8、Alpha1、Numpad0。");
            restoreHotkey = "Numpad9";
            BindConfig("General", "RestoreHotkey", ref restoreHotkey, "Numpad9",
                "还原最近一次备份的热键。");
            equipMode = 0;
            BindConfig("General", "EquipMode", ref equipMode, 0,
                "0=功法和神通+装备，1=只功法神通，2=只装备。");
            autoBackup = true;
            BindConfig("General", "AutoBackup", ref autoBackup, true,
                "每次一键装备前保存当前槽位；还原只使用基础 ID，不保存运行时对象。");
            backupDirectory = "";
            BindConfig("General", "BackupDirectory", ref backupDirectory, "",
                "备份目录；留空使用 BepInEx/config/MCS.EquipAll。");
            backupRetention = 3;
            BindConfig("General", "BackupRetention", ref backupRetention, 3,
                "历史备份保留份数（1-20）；另始终保留 last-backup.json。");
            activeSkillSlots = 6;
            BindConfig("Skills", "ActiveSkillSlots", ref activeSkillSlots, 6,
                "神通槽数量。界面已初始化时会读取真实字典数量，此值作为界面未打开时的兜底。");
            staticSkillSlots = 7;
            BindConfig("Skills", "StaticSkillSlots", ref staticSkillSlots, 7,
                "功法槽数量：主修、辅修1-4、遁术、元婴，通常为 7。界面已初始化时读取真实数量。");
            skillSelectionMode = 0;
            BindConfig("Skills", "SkillSelectionMode", ref skillSelectionMode, 0,
                "0=技能等级最高优先，1=物品ID较小优先，2=保留当前槽位再补空位。");
            equipSecondWeapon = false;
            BindConfig("Equipment", "EquipSecondWeapon", ref equipSecondWeapon, false,
                "已学 2231 且副武器槽为空时装备第二把武器。默认关闭，避免触发游戏装备 API 的替换歧义。");
            requireSameAvatar = true;
            BindConfig("Safety", "RequireSameAvatar", ref requireSameAvatar, true,
                "还原前核对角色 ID，防止把上一个角色的装备方案套到当前角色。");
            showActionMessages = true;
            BindConfig("General", "LogActions", ref showActionMessages, true,
                "输出每次操作的结果摘要；异常不会刷屏。");
            minimumActionIntervalSeconds = 2;
            BindConfig("Safety", "MinimumActionIntervalSeconds", ref minimumActionIntervalSeconds, 2,
                "同一热键两次操作的最小间隔，防止长按或输入法触发重复装备。");

            equipMode = Clamp(equipMode, 0, 2);
            backupRetention = Clamp(backupRetention, 1, 20);
            activeSkillSlots = Clamp(activeSkillSlots, 1, 64);
            staticSkillSlots = Clamp(staticSkillSlots, 1, 64);
            skillSelectionMode = Clamp(skillSelectionMode, 0, 2);
            minimumActionIntervalSeconds = Clamp(minimumActionIntervalSeconds, 1, 60);
            equipKey = ParseKeyCode(equipHotkey);
            restoreKey = ParseKeyCode(restoreHotkey);
            latestBackupPath = Path.Combine(GetBackupDirectory(), "last-backup.json");
            Config.Save();

            Log.LogInfo(string.Format(
                "[{0}] v{1} 已加载：装备={2}，还原={3}，模式={4}，自动备份={5}。",
                PluginName, PluginVersion, equipHotkey, restoreHotkey, equipMode, autoBackup));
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
                // ConfigEntry<T>.SettingChanged 的 sender 是 ConfigFile；变更项在 SettingChangedEventArgs 中。
                SettingChangedEventArgs eventArgs = e as SettingChangedEventArgs;
                ConfigEntryBase changed = eventArgs == null ? null : eventArgs.ChangedSetting;
                if (changed == null) return;
                object value = changed.BoxedValue;

                if (value is string)
                {
                    string stringValue = (string)value ?? "";
                    if (changed.Definition.Section == "General" &&
                        changed.Definition.Key == "EquipHotkey")
                    {
                        equipHotkey = stringValue;
                        equipKey = ParseKeyCode(equipHotkey);
                    }
                    else if (changed.Definition.Section == "General" &&
                             changed.Definition.Key == "RestoreHotkey")
                    {
                        restoreHotkey = stringValue;
                        restoreKey = ParseKeyCode(restoreHotkey);
                    }
                    else if (changed.Definition.Section == "General" &&
                             changed.Definition.Key == "BackupDirectory")
                    {
                        backupDirectory = stringValue;
                        latestBackupPath = Path.Combine(GetBackupDirectory(), "last-backup.json");
                    }
                }
                else if (value is int)
                {
                    int intValue = (int)value;
                    if (changed.Definition.Key == "EquipMode") equipMode = Clamp(intValue, 0, 2);
                    else if (changed.Definition.Key == "BackupRetention") backupRetention = Clamp(intValue, 1, 20);
                    else if (changed.Definition.Key == "ActiveSkillSlots") activeSkillSlots = Clamp(intValue, 1, 64);
                    else if (changed.Definition.Key == "StaticSkillSlots") staticSkillSlots = Clamp(intValue, 1, 64);
                    else if (changed.Definition.Key == "SkillSelectionMode") skillSelectionMode = Clamp(intValue, 0, 2);
                    else if (changed.Definition.Key == "MinimumActionIntervalSeconds")
                        minimumActionIntervalSeconds = Clamp(intValue, 1, 60);
                }
                else if (value is bool)
                {
                    bool boolValue = (bool)value;
                    if (changed.Definition.Key == "AutoBackup") autoBackup = boolValue;
                    else if (changed.Definition.Key == "EquipSecondWeapon") equipSecondWeapon = boolValue;
                    else if (changed.Definition.Key == "RequireSameAvatar") requireSameAvatar = boolValue;
                    else if (changed.Definition.Key == "LogActions") showActionMessages = boolValue;
                }
            }
            catch (Exception ex)
            {
                Log.LogDebug("配置热更新失败：" + ex.Message);
            }
        }

        private void Update()
        {
            bool wantsEquip = equipKey != KeyCode.None && Input.GetKeyDown(equipKey);
            bool wantsRestore = restoreKey != KeyCode.None && Input.GetKeyDown(restoreKey);
            if (!wantsEquip && !wantsRestore) return;
            if (Time.realtimeSinceStartup < nextActionTime) return;
            if (IsTextInputFocused()) return;
            if (IsBattleScene())
            {
                WarnAvatarOnce("当前处于战斗或敏感场景，已跳过装备操作。请在战斗外重试。");
                return;
            }

            nextActionTime = Time.realtimeSinceStartup + Math.Max(1, minimumActionIntervalSeconds);
            if (wantsEquip) EquipAll(); else RestoreFromBackup();
        }

        private static bool IsTextInputFocused()
        {
            try
            {
                EventSystem events = EventSystem.current;
                if (events == null || events.currentSelectedGameObject == null) return false;
                return events.currentSelectedGameObject.GetComponent<InputField>() != null;
            }
            catch
            {
                return false;
            }
        }

        private static KeyCode ParseKeyCode(string name)
        {
            if (string.IsNullOrWhiteSpace(name)) return KeyCode.None;
            KeyCode key;
            return Enum.TryParse(name.Trim(), true, out key) ? key : KeyCode.None;
        }

        private void EquipAll()
        {
            object avatar = GetCurrentAvatar();
            if (avatar == null)
            {
                WarnAvatarOnce("未找到当前角色，请先进入游戏并读取存档。");
                return;
            }

            try
            {
                if (autoBackup)
                {
                    EquipBackup backup = CreateBackup(avatar);
                    WriteBackup(backup);
                    Log.LogInfo("装备前备份已保存：" + latestBackupPath);
                }

                int gongfa = 0;
                int shentong = 0;
                int equipment = 0;
                List<string> problems = new List<string>();
                if (equipMode == 0 || equipMode == 1)
                {
                    int gongfaCount;
                    int shentongCount;
                    EquipSkills(avatar, out gongfaCount, out shentongCount, problems);
                    gongfa = gongfaCount;
                    shentong = shentongCount;
                }
                if (equipMode == 0 || equipMode == 2)
                    equipment = EquipEquipment(avatar, problems);

                if (showActionMessages)
                    Log.LogInfo(string.Format("装备完成：功法 {0}，神通 {1}，装备 {2}。",
                        gongfa, shentong, equipment));
                if (problems.Count > 0)
                    Log.LogWarning("装备操作部分项目已跳过：" + string.Join("；", problems.ToArray()));
            }
            catch (Exception ex)
            {
                Log.LogError("装备操作异常，未写入存档文件：" + ex.Message);
                Log.LogDebug(ex.StackTrace);
            }
        }

        private object GetCurrentAvatar()
        {
            try
            {
                Assembly assembly = GetGameAssembly();
                Type tools = assembly.GetType("Tools", false);
                object instance = GetStaticField(tools, "instance");
                if (instance == null) return null;
                return Invoke(instance, "getPlayer", Type.EmptyTypes, new object[0]);
            }
            catch (Exception ex)
            {
                Log.LogDebug("获取当前角色失败：" + ex.Message);
                return null;
            }
        }

        private Assembly GetGameAssembly()
        {
            return gameAssembly ?? (gameAssembly = Assembly.Load("Assembly-CSharp"));
        }

        private void EquipSkills(object avatar, out int gongfaCount, out int shentongCount,
            List<string> problems)
        {
            gongfaCount = 0;
            shentongCount = 0;
            List<SkillSnapshot> active = ReadSkills(avatar, "equipSkillList");
            List<SkillSnapshot> passive = ReadSkills(avatar, "equipStaticSkillList");
            int activeSlots = GetPanelSlotCount("ShenTongPanel", "AciveSkillDict", activeSkillSlots);
            int passiveSlots = GetPanelSlotCount("GongFaPanel", "PasstiveSkillDict", staticSkillSlots);

            List<SkillSnapshot> activePlan = BuildSkillPlan(avatar, "hasSkillList", active,
                activeSlots);
            List<SkillSnapshot> passivePlan = BuildSkillPlan(avatar, "hasStaticSkillList", passive,
                passiveSlots);

            gongfaCount = ApplySkillPlan(avatar, passivePlan, passive, "equipStaticSkillList",
                "UnEquipStaticSkill", "equipStaticSkill", problems);
            shentongCount = ApplySkillPlan(avatar, activePlan, active, "equipSkillList",
                "UnEquipSkill", "equipSkill", problems);

            // 功法等级影响 StaticSkill.resetSeid，装备完等级后必须再刷新一次。
            if (gongfaCount > 0)
            {
                Type staticSkill = GetGameAssembly().GetType("GUIPackage.StaticSkill", false);
                Invoke(null, staticSkill, "resetSeid", new[] { avatar.GetType() },
                    new object[] { avatar });
            }
            RefreshOpenSkillPanels();
        }

        private List<SkillSnapshot> BuildSkillPlan(object avatar, string learnedField,
            List<SkillSnapshot> current, int slotCount, string unequipMethod,
            string equipMethod, List<string> problems)
        {
            List<SkillSnapshot> learned = ReadSkills(avatar, learnedField);
            learned.RemoveAll(item => item == null || item.ItemId <= 0);
            if (skillSelectionMode == 2)
            {
                List<SkillSnapshot> selected = new List<SkillSnapshot>();
                HashSet<int> used = new HashSet<int>();
                foreach (SkillSnapshot item in current.OrderBy(item => item.ItemIndex))
                    AddUniqueSkill(selected, used, item);
                learned.Sort((left, right) => CompareLearnedSkills(left, right));
                foreach (SkillSnapshot item in learned)
                {
                    if (selected.Count >= slotCount) break;
                    AddUniqueSkill(selected, used, item);
                }
                return selected;
            }

            learned.Sort((left, right) => CompareLearnedSkills(left, right));
            if (skillSelectionMode == 1)
                learned.Sort((left, right) => left.ItemId.CompareTo(right.ItemId));

            List<SkillSnapshot> plan = new List<SkillSnapshot>();
            HashSet<int> ids = new HashSet<int>();
            foreach (SkillSnapshot item in learned)
            {
                if (plan.Count >= slotCount) break;
                AddUniqueSkill(plan, ids, item);
            }
            return plan;
        }

        private int CompareLearnedSkills(SkillSnapshot left, SkillSnapshot right)
        {
            int level = right.Level.CompareTo(left.Level);
            if (level != 0) return level;
            return right.ItemId.CompareTo(left.ItemId);
        }

        private static void AddUniqueSkill(List<SkillSnapshot> list, HashSet<int> used,
            SkillSnapshot item)
        {
            if (item == null || item.ItemId <= 0 || !used.Add(item.ItemId)) return;
            SkillSnapshot copy = item.Clone();
            copy.ItemIndex = list.Count;
            list.Add(copy);
        }

        private int ApplySkillPlan(object avatar, List<SkillSnapshot> plan,
            List<SkillSnapshot> current, string listField, string unequipMethod,
            string equipMethod, List<string> problems)
        {
            if (SkillPlansEqual(current, plan)) return plan.Count;

            Type avatarType = avatar.GetType();
            MethodInfo unequip = FindMethod(avatarType, unequipMethod, new[] { typeof(int) });
            MethodInfo equip = FindMethod(avatarType, equipMethod, new[] { typeof(int), typeof(int) });
            if (unequip == null || equip == null)
            {
                problems.Add("找不到 " + unequipMethod + "/" + equipMethod + "，游戏 API 可能已变化");
                return 0;
            }

            // 先全部卸下再按计划装备，绕开 equipSkill 遇到重复 ID 会提前 return 的问题。
            foreach (SkillSnapshot item in current)
            {
                try { Invoke(avatar, unequip, new object[] { item.ItemId }); }
                catch (Exception ex) { problems.Add("卸下技能 " + item.ItemId + " 失败：" + ex.Message); }
            }
            for (int index = 0; index < plan.Count; index++)
            {
                SkillSnapshot item = plan[index];
                item.ItemIndex = index;
                try
                {
                    Invoke(avatar, equip, new object[] { item.ItemId, index });
                    ApplySkillLevel(avatar, listField, item);
                }
                catch (Exception ex)
                {
                    problems.Add("装备技能 " + item.ItemId + " 失败：" + ex.Message);
                }
            }

            List<SkillSnapshot> actual = ReadSkills(avatar, listField);
            int matched = 0;
            for (int index = 0; index < plan.Count; index++)
            {
                if (index < actual.Count && actual[index].ItemId == plan[index].ItemId &&
                    actual[index].ItemIndex == index)
                    matched++;
            }
            return matched;
        }

        private static bool SkillPlansEqual(List<SkillSnapshot> current, List<SkillSnapshot> plan)
        {
            if (current.Count != plan.Count) return false;
            for (int index = 0; index < plan.Count; index++)
            {
                if (current[index].ItemId != plan[index].ItemId ||
                    current[index].ItemIndex != plan[index].ItemIndex ||
                    current[index].Level != plan[index].Level) return false;
            }
            return true;
        }

        private void ApplySkillLevel(object avatar, string listField, SkillSnapshot snapshot)
        {
            object list = GetInstanceField(avatar, listField);
            foreach (object item in Enumerate(list))
            {
                int itemId = ReadInt(item, "itemId", -1);
                int index = ReadInt(item, "itemIndex", -1);
                if (itemId != snapshot.ItemId || index != snapshot.ItemIndex) continue;
                SetInstanceField(item, "level", snapshot.Level);
                if (!string.IsNullOrEmpty(snapshot.Key))
                    SetInstanceField(item, "key", snapshot.Key);
                return;
            }
        }

        private int EquipEquipment(object avatar, List<string> problems)
        {
            object itemList = GetInstanceField(avatar, "itemList");
            Dictionary<int, ItemMeta> metadata = ReadItemMetadata();
            List<ItemCandidate> candidates = new List<ItemCandidate>();
            foreach (object item in EnumerateItems(itemList))
            {
                int itemId = ReadInt(item, "itemId", -1);
                string uuid = ReadString(item, "uuid", "");
                int count = ReadInt(item, "itemCount", 0);
                ItemMeta meta;
                if (itemId <= 0 || count <= 0 || string.IsNullOrEmpty(uuid) ||
                    !metadata.TryGetValue(itemId, out meta) || !EquipmentTypes.Contains(meta.Type))
                    continue;
                candidates.Add(new ItemCandidate(item, meta, uuid));
            }

            List<ItemCandidate> selected = new List<ItemCandidate>();
            foreach (int type in EquipmentTypes.OrderBy(value => value))
            {
                List<ItemCandidate> group = candidates.FindAll(item => item.Meta.Type == type);
                group.Sort((left, right) => CompareEquipment(left, right));
                if (group.Count > 0) selected.Add(new ItemCandidate(group[0], type));
                if (type == 0 && equipSecondWeapon && group.Count > 1 && IsSecondWeaponSlotEmpty())
                    selected.Add(new ItemCandidate(group[1], 6));
            }

            MethodInfo equip = FindMethod(avatar.GetType(), "YSequipItem",
                new[] { typeof(string), typeof(int), typeof(int) });
            if (equip == null)
            {
                problems.Add("找不到 Avatar.YSequipItem(string,int,int)");
                return 0;
            }

            int count = 0;
            foreach (ItemCandidate candidate in selected)
            {
                // 普通装备槽位等于物品类型；副武器固定使用 6，与游戏 Equip_Manager 一致。
                int key = candidate.SlotKey;
                int index = key;
                if (IsEquippedAt(avatar, candidate.Uuid, index))
                {
                    count++;
                    continue;
                }
                if (FindItemInBag(avatar, candidate.Uuid) == null)
                {
                    problems.Add("背包中找不到 " + candidate.Uuid + "，已跳过");
                    continue;
                }
                try
                {
                    Invoke(avatar, equip, new object[] { candidate.Uuid, index, key });
                    if (IsEquippedAt(avatar, candidate.Uuid, index)) count++;
                    else problems.Add("装备 " + candidate.Meta.ItemId + " 后未在槽位中找到，已跳过");
                }
                catch (Exception ex)
                {
                    problems.Add("装备 " + candidate.Meta.ItemId + " 失败：" + ex.Message);
                }
            }
            RefreshEquipmentPanel();
            return count;
        }

        private static int CompareEquipment(ItemCandidate left, ItemCandidate right)
        {
            int quality = right.Quality.CompareTo(left.Quality);
            if (quality != 0) return quality;
            int pinJie = right.PinJie.CompareTo(left.PinJie);
            if (pinJie != 0) return pinJie;
            int price = right.Meta.Price.CompareTo(left.Meta.Price);
            if (price != 0) return price;
            int durability = right.Durability.CompareTo(left.Durability);
            if (durability != 0) return durability;
            return left.Meta.ItemId.CompareTo(right.Meta.ItemId);
        }

        private bool HasSecondWeaponUnlock(object avatar)
        {
            try
            {
                MethodInfo check = FindMethod(avatar.GetType(), "checkHasStudyWuDaoSkillByID",
                    new[] { typeof(int) });
                if (check != null)
                {
                    object result = check.Invoke(avatar, new object[] { 2231 });
                    return result is bool && (bool)result;
                }
            }
            catch (Exception ex)
            {
                Log.LogDebug("副武器悟道检查失败，按未解锁处理：" + ex.Message);
            }
            return false;
        }

        private bool IsSecondWeaponSlotEmpty()
        {
            try
            {
                Type singleton = GetGameAssembly().GetType("GUIPackage.Singleton", false);
                object manager = GetStaticField(singleton, "equip");
                if (manager == null) return false;
                object slots = GetProperty(manager, "Equip");
                List<object> list = new List<object>(Enumerate(slots));
                if (list.Count <= 6) return false;
                int itemId = ReadInt(list[6], "itemID", 0);
                return itemId == -1;
            }
            catch
            {
                return false;
            }
        }

        private bool IsEquippedAt(object avatar, string uuid, int index)
        {
            foreach (object item in EnumerateItems(GetInstanceField(avatar, "equipItemList")))
            {
                if (ReadString(item, "uuid", "") == uuid && ReadInt(item, "itemIndex", -1) == index)
                    return true;
            }
            return false;
        }

        private object FindItemInBag(object avatar, string uuid)
        {
            foreach (object item in EnumerateItems(GetInstanceField(avatar, "itemList")))
            {
                if (ReadString(item, "uuid", "") == uuid) return item;
            }
            return null;
        }

        private void RestoreFromBackup()
        {
            object avatar = GetCurrentAvatar();
            if (avatar == null)
            {
                WarnAvatarOnce("未找到当前角色，无法还原。");
                return;
            }
            try
            {
                EquipBackup backup = ReadLatestBackup();
                if (backup == null) return;
                if (requireSameAvatar && !string.Equals(backup.AvatarId, GetAvatarId(avatar),
                    StringComparison.OrdinalIgnoreCase))
                {
                    Log.LogWarning("备份属于其他角色，已拒绝还原。如确认要跨角色使用，请关闭 RequireSameAvatar。");
                    return;
                }

                List<string> problems = new List<string>();
                int gongfa = 0;
                int shentong = 0;
                int equipment = 0;
                if (backup.SchemaVersion == 1)
                {
                    if (backup.PassiveSkills != null)
                        gongfa = ApplySkillPlan(avatar, CloneSkills(backup.PassiveSkills),
                            ReadSkills(avatar, "equipStaticSkillList"), "equipStaticSkillList",
                            "UnEquipStaticSkill", "equipStaticSkill", problems);
                    if (backup.ActiveSkills != null)
                        shentong = ApplySkillPlan(avatar, CloneSkills(backup.ActiveSkills),
                            ReadSkills(avatar, "equipSkillList"), "equipSkillList",
                            "UnEquipSkill", "equipSkill", problems);
                    if (backup.PassiveSkills != null)
                    {
                        Type staticSkill = GetGameAssembly().GetType("GUIPackage.StaticSkill", false);
                        Invoke(null, staticSkill, "resetSeid", new[] { avatar.GetType() },
                            new object[] { avatar });
                    }
                    if (backup.Equipment != null)
                        equipment = RestoreEquipment(avatar, backup.Equipment, problems);
                }
                else
                {
                    Log.LogWarning("不支持的备份版本：" + backup.SchemaVersion);
                    return;
                }

                RefreshOpenSkillPanels();
                if (showActionMessages)
                    Log.LogInfo(string.Format("还原完成：功法 {0}，神通 {1}，装备 {2}。",
                        gongfa, shentong, equipment));
                if (problems.Count > 0)
                    Log.LogWarning("部分备份项目无法还原：" + string.Join("；", problems.ToArray()));
            }
            catch (Exception ex)
            {
                Log.LogError("还原失败，未写入存档文件：" + ex.Message);
                Log.LogDebug(ex.StackTrace);
            }
        }

        private int RestoreEquipment(object avatar, List<EquipSnapshot> snapshots,
            List<string> problems)
        {
            MethodInfo unequip = FindMethod(avatar.GetType(), "YSUnequipItem",
                new[] { typeof(string), typeof(int) });
            MethodInfo equip = FindMethod(avatar.GetType(), "YSequipItem",
                new[] { typeof(string), typeof(int), typeof(int) });
            if (unequip == null || equip == null)
            {
                problems.Add("装备还原 API 缺失");
                return 0;
            }

            List<EquipSnapshot> current = ReadEquipment(avatar);
            foreach (EquipSnapshot item in current)
            {
                try { Invoke(avatar, unequip, new object[] { item.Uuid, item.ItemIndex }); }
                catch (Exception ex) { problems.Add("卸下装备 " + item.ItemId + " 失败：" + ex.Message); }
            }

            int restored = 0;
            foreach (EquipSnapshot item in snapshots)
            {
                object bagItem = FindItemInBag(avatar, item.Uuid);
                if (bagItem == null || ReadInt(bagItem, "itemId", -1) != item.ItemId)
                {
                    problems.Add("备份物品已不在背包：" + item.ItemId);
                    continue;
                }
                try
                {
                    Invoke(avatar, equip, new object[] { item.Uuid, item.ItemIndex, item.Key });
                    if (IsEquippedAt(avatar, item.Uuid, item.ItemIndex)) restored++;
                    else problems.Add("装备 " + item.ItemId + " 未出现在预期槽位");
                }
                catch (Exception ex)
                {
                    problems.Add("还原装备 " + item.ItemId + " 失败：" + ex.Message);
                }
            }
            RefreshEquipmentPanel();
            return restored;
        }

        private EquipBackup CreateBackup(object avatar)
        {
            EquipBackup backup = new EquipBackup();
            backup.AvatarId = GetAvatarId(avatar);
            backup.ActiveSkills = ReadSkills(avatar, "equipSkillList");
            backup.PassiveSkills = ReadSkills(avatar, "equipStaticSkillList");
            backup.Equipment = ReadEquipment(avatar);
            return backup;
        }

        private List<SkillSnapshot> ReadSkills(object avatar, string field)
        {
            List<SkillSnapshot> result = new List<SkillSnapshot>();
            foreach (object item in Enumerate(GetInstanceField(avatar, field)))
            {
                result.Add(new SkillSnapshot
                {
                    ItemId = ReadInt(item, "itemId", -1),
                    ItemIndex = ReadInt(item, "itemIndex", -1),
                    Level = ReadInt(item, "level", 1),
                    Key = ReadString(item, "key", "")
                });
            }
            result.Sort((left, right) => left.ItemIndex.CompareTo(right.ItemIndex));
            return result;
        }

        private List<EquipSnapshot> ReadEquipment(object avatar)
        {
            List<EquipSnapshot> result = new List<EquipSnapshot>();
            foreach (object item in EnumerateItems(GetInstanceField(avatar, "equipItemList")))
            {
                result.Add(new EquipSnapshot
                {
                    Uuid = ReadString(item, "uuid", ""),
                    ItemId = ReadInt(item, "itemId", -1),
                    ItemIndex = ReadInt(item, "itemIndex", -1),
                    Key = ReadInt(item, "itemIndex", 0)
                });
            }
            result.Sort((left, right) => left.ItemIndex.CompareTo(right.ItemIndex));
            return result;
        }

        private static List<SkillSnapshot> CloneSkills(List<SkillSnapshot> source)
        {
            List<SkillSnapshot> result = new List<SkillSnapshot>();
            foreach (SkillSnapshot item in source) result.Add(item.Clone());
            return result;
        }

        private string GetAvatarId(object avatar)
        {
            object id = GetInstanceField(avatar, "id");
            if (id == null)
            {
                PropertyInfo property = avatar.GetType().GetProperty("id",
                    BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
                if (property != null) id = property.GetValue(avatar, null);
            }
            return Convert.ToString(id, CultureInfo.InvariantCulture) ?? "";
        }

        private string GetBackupDirectory()
        {
            if (!string.IsNullOrWhiteSpace(backupDirectory)) return backupDirectory;
            return Path.Combine(Paths.ConfigPath, "MCS.EquipAll");
        }

        private void WriteBackup(EquipBackup backup)
        {
            string directory = GetBackupDirectory();
            Directory.CreateDirectory(directory);
            string timestamp = DateTime.Now.ToString("yyyyMMdd-HHmmss-fff", CultureInfo.InvariantCulture);
            string history = Path.Combine(directory, "equip-backup-" + timestamp + ".json");
            string json = JsonConvert.SerializeObject(backup, Formatting.Indented);
            AtomicWrite(history, json);
            AtomicWrite(latestBackupPath, json);
            PruneBackups(directory);
        }

        private EquipBackup ReadLatestBackup()
        {
            if (!File.Exists(latestBackupPath))
            {
                Log.LogWarning("没有最近备份：" + latestBackupPath);
                return null;
            }
            try
            {
                string json = File.ReadAllText(latestBackupPath);
                EquipBackup backup = JsonConvert.DeserializeObject<EquipBackup>(json);
                if (backup == null || backup.SchemaVersion != 1)
                {
                    Log.LogWarning("备份文件损坏或版本不支持，未执行还原。");
                    return null;
                }
                return backup;
            }
            catch (Exception ex)
            {
                Log.LogWarning("备份读取失败，未执行还原：" + ex.Message);
                return null;
            }
        }

        private static void AtomicWrite(string path, string content)
        {
            string temporary = path + ".tmp";
            File.WriteAllText(temporary, content, new UTF8Encoding(false));
            try
            {
                if (File.Exists(path)) File.Replace(temporary, path, null);
                else File.Move(temporary, path);
            }
            catch
            {
                File.Copy(temporary, path, true);
                File.Delete(temporary);
            }
        }

        private void PruneBackups(string directory)
        {
            try
            {
                List<string> files = Directory.GetFiles(directory, "equip-backup-*.json")
                    .OrderByDescending(path => path).ToList();
                for (int index = backupRetention; index < files.Count; index++)
                    File.Delete(files[index]);
            }
            catch (Exception ex)
            {
                Log.LogDebug("历史备份清理失败：" + ex.Message);
            }
        }

        private int GetPanelSlotCount(string panelField, string dictionaryField, int fallback)
        {
            try
            {
                Assembly assembly = GetGameAssembly();
                Type tabUi = assembly.GetType("Tab.TabUIMag", false);
                Type singleton = assembly.GetType("SingletonMono`1", false);
                if (tabUi == null || singleton == null) return fallback;
                Type closedSingleton = singleton.MakeGenericType(tabUi);
                object instance = GetStaticProperty(closedSingleton, "Instance");
                object panel = instance == null ? null : GetInstanceField(instance, panelField);
                if (panel == null || !ReadBool(panel, "_isInit", false)) return fallback;
                object dictionary = GetInstanceField(panel, dictionaryField);
                if (dictionary == null) return fallback;
                int count = 0;
                foreach (object ignored in Enumerate(dictionary)) count++;
                return count > 0 ? count : fallback;
            }
            catch
            {
                return fallback;
            }
        }

        private void RefreshOpenSkillPanels()
        {
            RefreshOpenPanel("ShenTongPanel");
            RefreshOpenPanel("GongFaPanel");
        }

        private void RefreshOpenPanel(string panelField)
        {
            try
            {
                Assembly assembly = GetGameAssembly();
                Type tabUi = assembly.GetType("Tab.TabUIMag", false);
                Type singleton = assembly.GetType("SingletonMono`1", false);
                if (tabUi == null || singleton == null) return;
                object instance = GetStaticProperty(singleton.MakeGenericType(tabUi), "Instance");
                object panel = instance == null ? null : GetInstanceField(instance, panelField);
                if (panel == null || !ReadBool(panel, "_isInit", false)) return;
                Invoke(panel, "LoadSkillData", Type.EmptyTypes, new object[0]);
            }
            catch (Exception ex)
            {
                Log.LogDebug("刷新已打开技能面板失败，下次打开会从角色数据重载：" + ex.Message);
            }
        }

        private void RefreshEquipmentPanel()
        {
            try
            {
                Type singleton = GetGameAssembly().GetType("GUIPackage.Singleton", false);
                object manager = GetStaticField(singleton, "equip");
                if (manager != null)
                    Invoke(manager, "LoadEquipment", Type.EmptyTypes, new object[0]);
            }
            catch (Exception ex)
            {
                Log.LogDebug("刷新装备面板失败，下次打开会重载：" + ex.Message);
            }
        }

        private Dictionary<int, ItemMeta> ReadItemMetadata()
        {
            Dictionary<int, ItemMeta> result = new Dictionary<int, ItemMeta>();
            Type dataType = GetGameAssembly().GetType("JSONClass._ItemJsonData", false);
            object dictionary = GetStaticField(dataType, "DataDict");
            foreach (object entry in Enumerate(dictionary))
            {
                int id = ReadInt(entry, "Key", -1);
                object value = GetProperty(entry, "Value");
                if (id < 0 || value == null) continue;
                result[id] = new ItemMeta
                {
                    ItemId = id,
                    Type = ReadInt(value, "type", -1),
                    Quality = ReadInt(value, "quality", 0),
                    PinJie = ReadInt(value, "typePinJie", 0),
                    Price = ReadInt(value, "price", 0)
                };
            }
            return result;
        }

        private static bool IsBattleScene()
        {
            try
            {
                Assembly assembly = Assembly.Load("Assembly-CSharp");
                Type roundManager = assembly.GetType("RoundManager", false);
                if (roundManager != null && GetStaticField(roundManager, "instance") != null)
                    return true;
                string scene = SceneManager.GetActiveScene().name;
                if (string.IsNullOrEmpty(scene)) return false;
                scene = scene.ToLowerInvariant();
                return scene.Contains("fight") || scene.Contains("battle") ||
                       scene.Contains("斗法") || scene.Contains("擂台") || scene.Contains("突破");
            }
            catch
            {
                try
                {
                    string scene = SceneManager.GetActiveScene().name;
                    if (string.IsNullOrEmpty(scene)) return true;
                    scene = scene.ToLowerInvariant();
                    return scene.Contains("fight") || scene.Contains("battle") ||
                           scene.Contains("斗法") || scene.Contains("擂台") || scene.Contains("突破");
                }
                catch
                {
                    // 无法判断场景时宁可跳过，也不要在潜在战斗中改装备。
                    return true;
                }
            }
        }

        private void WarnAvatarOnce(string message)
        {
            if (message == lastAvatarWarning && Time.realtimeSinceStartup - lastAvatarWarningTime < 30f)
                return;
            lastAvatarWarning = message;
            lastAvatarWarningTime = Time.realtimeSinceStartup;
            Log.LogWarning(message);
        }

        private static IEnumerable Enumerate(object value)
        {
            if (value == null) yield break;
            IEnumerable enumerable = value as IEnumerable;
            if (enumerable == null) yield break;
            foreach (object item in enumerable) yield return item;
        }

        private static IEnumerable EnumerateItems(object list)
        {
            if (list == null) yield break;
            // KBEngine.ITEM_INFO_LIST 本身不是 IEnumerable，实际列表在 values 字段。
            object values = GetInstanceField(list, "values");
            foreach (object item in Enumerate(values ?? list)) yield return item;
        }

        private static object GetInstanceField(object target, string name)
        {
            if (target == null) return null;
            Type type = target.GetType();
            while (type != null)
            {
                FieldInfo field = type.GetField(name,
                    BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
                if (field != null) return field.GetValue(target);
                type = type.BaseType;
            }
            return null;
        }

        private static object GetStaticField(Type type, string name)
        {
            if (type == null) return null;
            FieldInfo field = type.GetField(name,
                BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static);
            return field == null ? null : field.GetValue(null);
        }

        private static object GetStaticProperty(Type type, string name)
        {
            if (type == null) return null;
            PropertyInfo property = type.GetProperty(name,
                BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static);
            return property == null ? null : property.GetValue(null, null);
        }

        private static object GetProperty(object target, string name)
        {
            if (target == null) return null;
            PropertyInfo property = target.GetType().GetProperty(name,
                BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
            return property == null ? null : property.GetValue(target, null);
        }

        private static void SetInstanceField(object target, string name, object value)
        {
            Type type = target.GetType();
            while (type != null)
            {
                FieldInfo field = type.GetField(name,
                    BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
                if (field != null) { field.SetValue(target, value); return; }
                type = type.BaseType;
            }
        }

        private static object ReadMember(object target, string field)
        {
            object value = GetInstanceField(target, field);
            if (value != null || target == null) return value;
            PropertyInfo property = target.GetType().GetProperty(field,
                BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
            return property == null ? null : property.GetValue(target, null);
        }

        private static int ReadInt(object target, string field, int fallback)
        {
            object value = ReadMember(target, field);
            if (value == null) return fallback;
            try { return Convert.ToInt32(value, CultureInfo.InvariantCulture); }
            catch { return fallback; }
        }

        private static bool ReadBool(object target, string field, bool fallback)
        {
            object value = ReadMember(target, field);
            if (value == null) return fallback;
            try { return Convert.ToBoolean(value, CultureInfo.InvariantCulture); }
            catch { return fallback; }
        }

        private static string ReadString(object target, string field, string fallback)
        {
            object value = ReadMember(target, field);
            return value == null ? fallback : Convert.ToString(value, CultureInfo.InvariantCulture);
        }

        private static int ReadSeidInt(object item, string key, int fallback)
        {
            object seid = GetInstanceField(item, "Seid");
            if (seid == null) return fallback;
            try
            {
                MethodInfo getField = seid.GetType().GetMethod("GetField", new[] { typeof(string) });
                object field = getField == null ? null : getField.Invoke(seid, new object[] { key });
                if (field == null) return fallback;
                object value = field.GetType().GetProperty("I");
                return value == null ? fallback : Convert.ToInt32(value.GetValue(field, null),
                    CultureInfo.InvariantCulture);
            }
            catch { return fallback; }
        }

        private static MethodInfo FindMethod(Type type, string name, Type[] parameters)
        {
            if (type == null) return null;
            MethodInfo method = type.GetMethod(name, BindingFlags.Public | BindingFlags.NonPublic |
                BindingFlags.Instance | BindingFlags.Static, null, parameters, null);
            return method;
        }

        private static object Invoke(object target, string name, Type[] parameters, object[] arguments)
        {
            MethodInfo method = FindMethod(target.GetType(), name, parameters);
            if (method == null) throw new MissingMethodException(target.GetType().FullName, name);
            try { return method.Invoke(target, arguments); }
            catch (TargetInvocationException ex)
            {
                if (ex.InnerException != null) throw ex.InnerException;
                throw;
            }
        }

        private static object Invoke(object target, Type type, string name, Type[] parameters,
            object[] arguments)
        {
            MethodInfo method = FindMethod(type, name, parameters);
            if (method == null) throw new MissingMethodException(type == null ? "?" : type.FullName, name);
            try { return method.Invoke(target, arguments); }
            catch (TargetInvocationException ex)
            {
                if (ex.InnerException != null) throw ex.InnerException;
                throw;
            }
        }

        private static int Clamp(int value, int minimum, int maximum)
        {
            return value < minimum ? minimum : (value > maximum ? maximum : value);
        }

        [Serializable]
        private sealed class SkillSnapshot
        {
            public int ItemId;
            public int ItemIndex;
            public int Level = 1;
            public string Key = "";

            public SkillSnapshot Clone()
            {
                return new SkillSnapshot
                {
                    ItemId = ItemId,
                    ItemIndex = ItemIndex,
                    Level = Level,
                    Key = Key
                };
            }
        }

        [Serializable]
        private sealed class EquipSnapshot
        {
            public string Uuid = "";
            public int ItemId;
            public int ItemIndex;
            public int Key;
        }

        [Serializable]
        private sealed class EquipBackup
        {
            public int SchemaVersion = 1;
            public string AvatarId = "";
            public DateTime CreatedAt = DateTime.Now;
            public List<SkillSnapshot> ActiveSkills = new List<SkillSnapshot>();
            public List<SkillSnapshot> PassiveSkills = new List<SkillSnapshot>();
            public List<EquipSnapshot> Equipment = new List<EquipSnapshot>();
        }

        private sealed class ItemMeta
        {
            public int ItemId;
            public int Type;
            public int Quality;
            public int PinJie;
            public int Price;
        }

        private sealed class ItemCandidate
        {
            public readonly object Item;
            public readonly ItemMeta Meta;
            public readonly string Uuid;
            public readonly int Quality;
            public readonly int PinJie;
            public readonly int Durability;
            public readonly int SlotKey;

            public ItemCandidate(object item, ItemMeta meta, string uuid)
                : this(item, meta, uuid, meta.Type)
            {
            }

            public ItemCandidate(ItemCandidate source, int slotKey)
            {
                Item = source.Item;
                Meta = source.Meta;
                Uuid = source.Uuid;
                Quality = source.Quality;
                PinJie = source.PinJie;
                Durability = source.Durability;
                SlotKey = slotKey;
            }

            private ItemCandidate(object item, ItemMeta meta, string uuid, int slotKey)
            {
                Item = item;
                Meta = meta;
                Uuid = uuid;
                SlotKey = slotKey;
                Quality = ReadSeidInt(item, "quality", meta.Quality);
                PinJie = ReadSeidInt(item, "QPingZhi", meta.PinJie);
                Durability = ReadSeidInt(item, "NaiJiu", 0);
            }
        }
    }
}
