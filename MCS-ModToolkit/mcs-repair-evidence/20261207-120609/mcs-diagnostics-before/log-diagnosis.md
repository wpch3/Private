# 觅长生 Mod 日志诊断报告

- **日志文件**: `<OUTPUT>\LogOutput.sanitized.log`
- **生成时间**: 2026-12-07 12:06:09
- **日志总行数**: 11750
- **报错总数**: 110
- **已加载插件行**: 328
- **Could not load 数**: 2
- **日志中识别到的工坊 Mod ID 数**: 1

## 报错分类汇总

| 根因 | 严重度 | 数量 |
|------|--------|------|
| HH_MaiJiu 程序集类型解析失败（版本不匹配） | 严重 | 17 |
| Next 配置类型不支持（Next 版本过旧） | 严重 | 8 |
| Next 副本 JSON 解析失败（Next 版本过旧/数据格式不符） | 严重 | 5 |
| Harmony 补丁 addItem 冲突（多 Mod 同补丁） | 中 | 6 |
| Mod 声明与 MaiJiu.MCS.Pet 不兼容 | 中 | 1 |
| NextMoreCommand 依赖 GUID 不匹配 | 低 | 1 |
| AutoCheckModIdConflict 检查器自身空引用崩溃 | 低 | 9 |
| 配置文件含非法数字（...） | 中 | 1 |
| XinYuYueTools 加载失败 | 低 | 1 |
| MCSExtraTools 初始化失败（多为 HH_MaiJiu 连锁） | 中 | 22 |
| 其他未分类 | 提示 | 11 |

## HH_MaiJiu 程序集类型解析失败（版本不匹配）（严重，17 条）

**根因**：埋久工具库提供的 HH_MaiJiu.dll 版本与依赖它的 Mod 编译时版本不一致，反射加载字段类型时找不到对应类型。

**修复建议**：
1. 到创意工坊把「埋久工具库」更新到最新版（确保 HH_MaiJiu.dll 版本足够新）。
2. 同步更新受影响的 Mod：自定义动态立绘、多人战斗拓展、灵兽框架、九州 到匹配版本。
3. 确认 HH_MaiJiu.dll 与这些 Mod 的 dll 都在 BepInEx/plugins 下，且无多份副本。

**受影响日志行**（前 10 条）：
```
L3567: [Error  :MCSExtraTools] Could not load type of field 'MaiJiu.MCS.MJSpine.IndexData:<位置>k__BackingField' (0) due to: Could not resolve type with token 0100002e (from typeref, class/assembly MaiJiu.MCS.HH.Util.Index, HH_MaiJiu, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null) assembly:HH_MaiJiu, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null type:MaiJiu.MCS.HH.Util.Index member:(null) signature:<none>
L3574: [Error  :MCSExtraTools] Could not load type of field 'MaiJiu.MCS.MoreFight.Patch.UIHeadPanelPatch:TeamUI' (0) due to: Could not resolve type with token 0100009f (from typeref, class/assembly MaiJiu.MCS.HH.Custom.KeyCall, HH_MaiJiu, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null) assembly:HH_MaiJiu, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null type:MaiJiu.MCS.HH.Custom.KeyCall member:(null) signature:<none>
L3581: [Error  :MCSExtraTools] Could not load type of field 'MaiJiu.MCS.Pet.Scene.MJMove:MJMoveDir' (0) due to: Could not resolve type with token 0100003b (from typeref, class/assembly MaiJiu.MCS.HH.Scene.MoveDirs, HH_MaiJiu, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null) assembly:HH_MaiJiu, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null type:MaiJiu.MCS.HH.Scene.MoveDirs member:(null) signature:<none>
L3583: [Error  :MCSExtraTools] Could not load type of field 'MaiJiu.MCS.Pet.PetManager.SpineConfig:<信息面板>k__BackingField' (1) due to: Could not resolve type with token 0100005f (from typeref, class/assembly MaiJiu.MCS.HH.Util.IndexData, HH_MaiJiu, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null) assembly:HH_MaiJiu, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null type:MaiJiu.MCS.HH.Util.IndexData member:(null) signature:<none>
L3585: [Error  :MCSExtraTools] Could not load type of field 'MaiJiu.MCS.Pet.PetManager.UIPetTabPanel:move' (3) due to: Could not resolve type with token 01000063 (from typeref, class/assembly MaiJiu.MCS.HH.Util.UIMove, HH_MaiJiu, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null) assembly:HH_MaiJiu, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null type:MaiJiu.MCS.HH.Util.UIMove member:(null) signature:<none>
L3594: [Error  :MCSExtraTools] Could not load type of field 'MaiJiu.MCS.MJSpine.IndexData:<位置>k__BackingField' (0) due to: Could not resolve type with token 0100002e (from typeref, class/assembly MaiJiu.MCS.HH.Util.Index, HH_MaiJiu, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null) assembly:HH_MaiJiu, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null type:MaiJiu.MCS.HH.Util.Index member:(null) signature:<none>
L3601: [Error  :MCSExtraTools] Could not load type of field 'MaiJiu.MCS.MoreFight.Patch.UIHeadPanelPatch:TeamUI' (0) due to: Could not resolve type with token 0100009f (from typeref, class/assembly MaiJiu.MCS.HH.Custom.KeyCall, HH_MaiJiu, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null) assembly:HH_MaiJiu, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null type:MaiJiu.MCS.HH.Custom.KeyCall member:(null) signature:<none>
L3608: [Error  :MCSExtraTools] Could not load type of field 'MaiJiu.MCS.Pet.Scene.MJMove:MJMoveDir' (0) due to: Could not resolve type with token 0100003b (from typeref, class/assembly MaiJiu.MCS.HH.Scene.MoveDirs, HH_MaiJiu, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null) assembly:HH_MaiJiu, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null type:MaiJiu.MCS.HH.Scene.MoveDirs member:(null) signature:<none>
L3610: [Error  :MCSExtraTools] Could not load type of field 'MaiJiu.MCS.Pet.PetManager.SpineConfig:<信息面板>k__BackingField' (1) due to: Could not resolve type with token 0100005f (from typeref, class/assembly MaiJiu.MCS.HH.Util.IndexData, HH_MaiJiu, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null) assembly:HH_MaiJiu, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null type:MaiJiu.MCS.HH.Util.IndexData member:(null) signature:<none>
L3612: [Error  :MCSExtraTools] Could not load type of field 'MaiJiu.MCS.Pet.PetManager.UIPetTabPanel:move' (3) due to: Could not resolve type with token 01000063 (from typeref, class/assembly MaiJiu.MCS.HH.Util.UIMove, HH_MaiJiu, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null) assembly:HH_MaiJiu, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null type:MaiJiu.MCS.HH.Util.UIMove member:(null) signature:<none>
```

## Next 配置类型不支持（Next 版本过旧）（严重，8 条）

**根因**：部分 Mod 使用了 Next 较新版本才支持的配置类型（Dropdown/Custom），当前 Next 框架版本过旧无法识别。

**修复建议**：
1. 把 Next 前置框架（Next - Mod前置框架）更新到创意工坊最新版。
2. Next 升级后重启游戏，这些配置项即可正常识别。

**受影响日志行**（前 10 条）：
```
L4123: [Error  :      Next] System.Exception: Unknown mod setting type: Dropdown
L4299: [Error  :      Next] System.Exception: Unknown mod setting type: Custom
L4375: [Error  :      Next] System.Exception: Unknown mod setting type: Toggle
L4445: [Error  :      Next] System.Exception: Unknown mod setting type: Toggle
L4485: [Error  :      Next] System.Exception: Unknown mod setting type: Dropdown
L4517: [Error  :      Next] System.Exception: Unknown mod setting type: Toggle
L4569: [Error  :      Next] System.Exception: Unknown mod setting type: Toggle
L4961: [Error  :      Next] System.Exception: Unknown mod setting type: Toggle
```

## Next 副本 JSON 解析失败（Next 版本过旧/数据格式不符）（严重，5 条）

**根因**：Mod 的 Data/FuBenJsonData/*/RandomMap.json 在 Next 当前版本下解析时抛空引用，通常是 Next 版本过旧，或该 JSON 格式与 Next 不兼容。

**修复建议**：
1. 升级 Next 前置框架到最新版（多数情况可解决）。
2. 若升级后仍报错，找到报错日志里点名的 Mod（灵界/九州/雍州/颍州/多人战斗拓展），到工坊检查其 RandomMap.json 是否为最新格式，或更新该 Mod。

**受影响日志行**（前 10 条）：
```
L8237: [Error  :      Next]     SkySwordKill.Next.Mod.ModLoadException: 文件 <WORKSHOP>\2968233692\plugins\Next\mod灵界/Data\FuBenJsonData\10281\RandomMap.json 解析失败 ---> System.NullReferenceException: Object reference not set to an instance of an object
L10608: [Error  :      Next]     SkySwordKill.Next.Mod.ModLoadException: 文件 <WORKSHOP>\3482535732\plugins\Next\mod九州/Data\FuBenJsonData\32000\RandomMap.json 解析失败 ---> System.NullReferenceException: Object reference not set to an instance of an object
L10724: [Error  :      Next]     SkySwordKill.Next.Mod.ModLoadException: 文件 <WORKSHOP>\3482535732\plugins\Next\mod雍州/Data\FuBenJsonData\75000\RandomMap.json 解析失败 ---> System.NullReferenceException: Object reference not set to an instance of an object
L10780: [Error  :      Next]     SkySwordKill.Next.Mod.ModLoadException: 文件 <WORKSHOP>\3482535732\plugins\Next\mod颍州/Data\FuBenJsonData\74010\RandomMap.json 解析失败 ---> System.NullReferenceException: Object reference not set to an instance of an object
L11059: [Error  :      Next]     SkySwordKill.Next.Mod.ModLoadException: 文件 <WORKSHOP>\3582099627\plugins\Next\mod多人战斗拓展/Data\FuBenJsonData\10181\RandomMap.json 解析失败 ---> System.NullReferenceException: Object reference not set to an instance of an object
```

## Harmony 补丁 addItem 冲突（多 Mod 同补丁）（中，6 条）

**根因**：等价交换转化桌等 Mod 用 Harmony 补丁 KBEngine.Avatar.addItem，补丁参数索引无效，且常因多个 Mod 同时补丁同一方法而冲突。

**修复建议**：
1. 更新「等价交换转化桌」到最新版。
2. 用二分法排查：暂时禁用其他补丁 addItem 的 Mod，定位冲突源后二选一。
3. 该错误一般不影响游戏主流程，快捷键功能仍可用，但建议消除以避免潜在崩溃。

**受影响日志行**（前 10 条）：
```
L640: [Error  :  HarmonyX] Failed to patch void KBEngine.Avatar::addItem(int itemID, int Count, JSONObject _seid, bool ShowText): System.Exception: Parameter __args does not contain a valid index
L846: [Error  :  HarmonyX] Failed to patch void KBEngine.Avatar::addItem(int itemID, int Count, JSONObject _seid, bool ShowText): System.Exception: Parameter __args does not contain a valid index
L980: [Error  :  HarmonyX] Failed to patch void KBEngine.Avatar::addItem(int itemID, int Count, JSONObject _seid, bool ShowText): System.Exception: Parameter __args does not contain a valid index
L3843: [Error  :  HarmonyX] Failed to patch void KBEngine.Avatar::addItem(int itemID, int Count, JSONObject _seid, bool ShowText): System.Exception: Parameter __args does not contain a valid index
L3909: [Error  :  HarmonyX] Failed to patch void KBEngine.Avatar::addItem(int itemID, int Count, JSONObject _seid, bool ShowText): System.Exception: Parameter __args does not contain a valid index
L3919: [Error  :  HarmonyX] Failed to patch void KBEngine.Avatar::addItem(int itemID, int Count, JSONObject _seid, bool ShowText): System.Exception: Parameter __args does not contain a valid index
```

## Mod 声明与 MaiJiu.MCS.Pet 不兼容（中，1 条）

**根因**：MCSQuanLiuPaiData 声明了与灵兽系统 (MaiJiu.MCS.Pet) 的硬不兼容。

**修复建议**：
1. 更新 MCSQuanLiuPaiData 到支持当前灵兽框架的版本。
2. 或更新灵兽框架 (PetSystem) 到与该 Mod 兼容的版本。

**受影响日志行**（前 10 条）：
```
L40: [Error  :   BepInEx] Could not load [MCSQuanLiuPaiData 1.0.0] because it is incompatible with: MaiJiu.MCS.Pet
```

## NextMoreCommand 依赖 GUID 不匹配（低，1 条）

**根因**：UnsubscribeNextMoreCommandOld 依赖旧版插件 ID skyswordkill.plugin.NextMoreCommand，但你装的是新版 NextMoreCommands（插件 ID 不同），导致依赖声明对不上。

**修复建议**：
1. 卸载 UnsubscribeNextMoreCommandOld（它仅用于清理旧版，新版 NextMoreCommands 已不需要）。
2. 或确认 NextMoreCommands 为最新版后，移除这个清理工具。

**受影响日志行**（前 10 条）：
```
L2402: [Error  :   BepInEx] Could not load [UnsubscribeNextMoreCommandOld 1.0.0] because it has missing dependencies: skyswordkill.plugin.NextMoreCommand
```

## AutoCheckModIdConflict 检查器自身空引用崩溃（低，9 条）

**根因**：AutoCheckModIdConflict 这个诊断 Mod 自身代码在读取某些 Mod 元数据时字段缺失，抛出空引用（错误信息与 Object reference not set 通常在相邻两行）。不是被检查 Mod 的问题。

**修复建议**：
1. 更新 AutoCheckModIdConflict 到最新版。
2. 若仍崩溃，可临时禁用它——它只是诊断工具，不影响游戏运行。

**受影响日志行**（前 10 条）：
```
L5053: [Error  :AutoCheckModIdConflict] 载入Mod【黑市商人】的ModIdData时出错
L5165: [Error  :AutoCheckModIdConflict] 载入Mod【异火传说】的ModIdData时出错
L5189: [Error  :AutoCheckModIdConflict] 载入Mod【更多奇遇】的ModIdData时出错
L5333: [Error  :AutoCheckModIdConflict] 载入Mod【开局抽到锦鲤福袋】的ModIdData时出错
L5713: [Error  :AutoCheckModIdConflict] 载入Mod【月之公主菈妮】的ModIdData时出错
L6139: [Error  :AutoCheckModIdConflict] 载入Mod【开局战败】的ModIdData时出错
L6528: [Error  :AutoCheckModIdConflict] 载入Mod【神州折剑录】的ModIdData时出错
L8714: [Error  :AutoCheckModIdConflict] 载入Mod【羲和的觅长生世界Mod】的ModIdData时出错
L10459: [Error  :AutoCheckModIdConflict] 载入Mod【modNPC助力培养突破(测)】的ModIdData时出错
```

## 配置文件含非法数字（...）（中，1 条）

**根因**：某个 Next Mod 的配置 JSON 里把数值写成了 '...'，导致 Newtonsoft.Json 解析失败。

**修复建议**：
1. 用 scan_workshop_mods.py --scan-json 扫描 plugins/Next 下所有 json，定位含 '...' 的配置文件。
2. 手动把该数值修正为合法数字后重启游戏。

**受影响日志行**（前 10 条）：
```
L4739: [Error  :      Next] Newtonsoft.Json.JsonReaderException: Input string '...' is not a valid number. Path 'Settings[0]', line 6, position 21.
```

## XinYuYueTools 加载失败（低，1 条）

**根因**：XinYuYueTools 插件加载过程报错，可能依赖缺失或与游戏版本不匹配。

**修复建议**：
1. 到工坊检查 XinYuYueTools 是否为最新版本，更新或重新订阅。

**受影响日志行**（前 10 条）：
```
L3488: [Error  :XinYuYueTools] XinYuYueTools 加载
```

## MCSExtraTools 初始化失败（多为 HH_MaiJiu 连锁）（中，22 条）

**根因**：多为 HH_MaiJiu 版本不匹配的连锁反应——MCSExtraTools 通过反射初始化物品吸收、NPC 物品吸收、物品类型时，因目标 Mod 依赖的 HH_MaiJiu 类型无法解析而失败。

**修复建议**：
1. 优先修复 HH_MaiJiu 版本不匹配（见对应分类），本类报错通常随之消失。

**受影响日志行**（前 10 条）：
```
L3562: [Error  :MCSExtraTools] 觅长生世界拓展初始化物品吸收效果失败！
L3564: [Error  :MCSExtraTools] 自动反射初始化出现问题，目标程序集信息：MaiJiu.MCS.MJSpine, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null，路径：<WORKSHOP>\3033711351\plugins\MaiJiu.MCS.MJSpine.dll，错误日志：
L3569: [Error  :MCSExtraTools] 觅长生世界拓展初始化物品吸收效果失败！
L3571: [Error  :MCSExtraTools] 自动反射初始化出现问题，目标程序集信息：MaiJiu.MCS.MoreFight, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null，路径：<WORKSHOP>\3582099627\plugins\MaiJiu.MCS.MoreFight.dll，错误日志：
L3576: [Error  :MCSExtraTools] 觅长生世界拓展初始化物品吸收效果失败！
L3578: [Error  :MCSExtraTools] 自动反射初始化出现问题，目标程序集信息：PetSystem, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null，路径：<WORKSHOP>\3091540214\plugins\PetSystem.dll，错误日志：
L3589: [Error  :MCSExtraTools] 觅长生世界拓展初始化NPC物品吸收效果失败！
L3591: [Error  :MCSExtraTools] 自动反射初始化出现问题，目标程序集信息：MaiJiu.MCS.MJSpine, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null，路径：<WORKSHOP>\3033711351\plugins\MaiJiu.MCS.MJSpine.dll，错误日志：
L3596: [Error  :MCSExtraTools] 觅长生世界拓展初始化NPC物品吸收效果失败！
L3598: [Error  :MCSExtraTools] 自动反射初始化出现问题，目标程序集信息：MaiJiu.MCS.MoreFight, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null，路径：<WORKSHOP>\3582099627\plugins\MaiJiu.MCS.MoreFight.dll，错误日志：
```

## 日志中出现的全部工坊 Mod ID

以下 ID 可配合工坊链接核对：`https://steamcommunity.com/sharedfiles/filedetails/?id=<ID>`

- 2824349934

## 其他未分类错误（需人工查看）

```
L3565: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown.
L3572: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown.
L3579: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown.
L3592: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown.
L3599: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown.
L3606: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown.
L3619: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown.
L3634: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown.
L3641: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown.
L3648: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown.
L3661: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown.
```
