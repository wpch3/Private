# McsEquipAll — 觅长生一键功法、神通与装备

## 功能

- 读取 `Tools.instance.getPlayer()` 返回的当前角色，不长期缓存角色对象。
- 从 `hasSkillList` / `hasStaticSkillList` 选择已学技能，填入神通槽和功法槽。
- 从背包 `itemList.values` 选择装备，使用 `Avatar.YSequipItem(string UUID, int index, int key)` 装备。
- 装备前保存技能 ID、等级、槽位和装备 UUID；支持热键还原，备份可跨重启读取。
- 战斗、斗法、擂台、突破场景和文本输入框聚焦时跳过操作。
- 只调用游戏 API，不直接写存档文件。

“所有技能”受槽位数量限制，因此实际行为是：按配置规则选择最优技能填满可用槽；装备按类型选择最高品质的一项。

## 配置

文件：`BepInEx/config/MCS.EquipAll.cfg`

| Section / Key | 默认值 | 说明 |
|---|---:|---|
| `General / EquipHotkey` | `Numpad0` | 装备热键，Unity KeyCode 名称 |
| `General / RestoreHotkey` | `Numpad9` | 还原热键 |
| `General / EquipMode` | `0` | 0=技能+装备，1=只技能，2=只装备 |
| `General / AutoBackup` | `true` | 装备前自动备份 |
| `General / BackupDirectory` | 空 | 默认 `BepInEx/config/MCS.EquipAll` |
| `General / BackupRetention` | `3` | 历史备份保留 1-20 份 |
| `General / LogActions` | `true` | 输出操作摘要 |
| `Skills / ActiveSkillSlots` | `6` | 神通槽兜底数量；面板已初始化时读取真实字典 |
| `Skills / StaticSkillSlots` | `7` | 功法槽兜底数量：主修、辅修1-4、遁术、元婴 |
| `Skills / SkillSelectionMode` | `0` | 0=等级最高，1=物品ID较小，2=保留当前再补空 |
| `Equipment / EquipSecondWeapon` | `false` | 已学 2231 且副武器为空时装备第二把武器 |
| `Safety / RequireSameAvatar` | `true` | 还原前核对角色 ID |
| `Safety / MinimumActionIntervalSeconds` | `2` | 防止热键重复触发，最小 1 秒 |

## 装备规则

技能：

1. 去重，按等级/物品 ID 排序；
2. 先卸下当前技能，再按计划装备，绕开游戏 `equipSkill` 遇到重复 ID 会提前返回的问题；
3. 恢复备份中的技能等级，并刷新功法 Seid；
4. 面板已打开时调用 `LoadSkillData()`，未打开时下次打开自动重载。

装备：

- 类型 `0/1/2/9/14` 分别对应武器、防具、饰品、丹炉、灵舟；
- 优先品质，其次品阶、价格、耐久和物品 ID；
- 只使用 UUID 重载，不使用会消耗物品的 `YSequipItem(int itemID, ...)`；
- 每次调用后检查目标槽位，失败项记录原因，不把失败计入成功数。

## 备份与还原

默认文件：

- `last-backup.json`：最近一次备份；
- `equip-backup-YYYYMMDD-HHmmss-fff.json`：历史备份。

备份只包含基础 ID、UUID、槽位和技能等级，不序列化运行时对象。还原前核对角色 ID；若备份物品已不在背包，会跳过并说明，不会凭空生成物品。

## 构建与部署

```bash
python 02_工作区/scripts/build_mods.py build --mod equip --deploy \
  --game-path "D:/Steam/steamapps/common/觅长生"
```

## 验证建议

1. 进入战斗外场景，先手动记录当前装备。
2. 按 `Numpad0`，确认日志中的功法/神通/装备数量。
3. 打开功法、神通和装备面板，确认显示与角色数据一致。
4. 按 `Numpad9`，确认恢复原槽位。
5. 再测试一次空技能/空装备备份，确认能恢复为空。
6. 最后在战斗中按热键，确认被安全跳过。

## 兼容边界

实现参考了当前公开反编译 API，但游戏更新仍可能改变字段或方法签名。所有反射调用都有异常兜底；API 缺失时会给出明确提示并跳过，不会直接改写存档。当前沙箱无法编译和游戏内测试，首次部署前请先备份配置与存档。
