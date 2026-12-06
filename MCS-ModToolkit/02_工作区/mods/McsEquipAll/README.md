# McsEquipAll — 觅长生一键装备所有功法神通与装备

## 功能

一键让玩家装备**所有已学会的功法、神通、装备**。

核心能力（详见 [思维区/架构分析.md D4](../../01_思维区/架构分析.md)）：

1. **一键全装备**：热键触发，遍历已学会的功法/神通与背包装备，填入对应槽位。
2. **配置化模式**：可设"全部装备 / 只装备功法神通 / 只装备装备"。
3. **自动备份与还原**：装备前自动备份当前状态，热键一键还原。
4. **槽位不足跳过**：遇到槽位不足时跳过该项，不崩溃。
5. **存档安全**：通过游戏装备 API 操作，不修改存档底层结构，保证存档兼容。

## 配置项

配置文件路径：`BepInEx/config/MCS.EquipAll.cfg`

| 配置 | 默认值 | 说明 |
|------|--------|------|
| 装备热键 | Numpad0 | 触发一键装备的热键 |
| 还原热键 | Numpad9 | 从备份还原装备的热键 |
| 装备模式 | 0 | 0=全部, 1=只功法神通, 2=只装备 |
| 操作前自动备份 | 开 | 执行装备前自动备份当前状态 |
| 备份目录 | 空 | 备份文件保存目录，留空用 BepInEx/config |

## 编译

1. 用 Visual Studio 打开 `McsEquipAll.csproj`。
2. 设置环境变量 `McsPath` 指向觅长生游戏根目录。
3. 引用程序集：BepInEx（`BepInEx.dll`、`0Harmony.dll`）+ 游戏程序集（`UnityEngine.dll`、`Assembly-CSharp.dll`、`Newtonsoft.Json.dll` 等，见 csproj）。
4. 编译 Release，输出 `McsEquipAll.dll`。

## 部署

1. 把 `McsEquipAll.dll` 复制到 `BepInEx/plugins/`。
2. 重启游戏。
3. 进入游戏后，按默认 **小键盘 0** 一键全装备，按 **小键盘 9** 还原。
4. 在 `LogOutput.log` 搜索 `觅长生一键全装备`，确认加载完成与装备结果。

## 重要说明：API 名称需反编译确认

本 Mod 通过**反射**调用游戏 Avatar 的装备方法（如 `GetGongfaSlots`、`EquipGongfa`、`GetAllEquips` 等）。这些方法名是**基于觅长生常见结构的占位**，实际名称需你用反编译工具（dnSpy / ILSpy）打开 `觅长生_Data/Managed/Assembly-CSharp.dll` 确认后，在代码的 `SafeInvoke` / `FindMethod` 调用处替换。

- 代码已做**安全兜底**：方法名对不上时返回 0 / null，只记调试日志，**不会崩溃**。
- 反编译确认真实方法名后，把 `EquipGongfaShentong`、`EquipAllEquips`、`BackupEquipState` 里的方法名字符串替换即可。

## 设计红线

- 不修改存档底层结构，只通过游戏装备接口操作。
- 操作前备份，可一键还原，降低风险。
- 槽位不足时跳过而非崩溃。
- 所有反射调用带 try-catch 兜底，目标方法不存在时优雅降级。
