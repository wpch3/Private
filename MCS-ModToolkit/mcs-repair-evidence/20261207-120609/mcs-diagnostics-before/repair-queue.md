# 觅长生 400+ Mod 修复任务队列

- 生成时间：2026-12-07T12:06:38
- 已清点 Mod：459
- 有静态问题证据：89
- 待游戏内验证：370
- 队列任务：248

> 静态扫描不能证明 Mod 已修复。每个任务必须记录备份、改动、复测日志和回滚结果。

## 优先级统计

| 优先级 | 任务数 |
|--------|--------|
| P0 | 37 |
| P1 | 91 |
| P2 | 119 |
| P3 | 1 |

## 任务清单

| 任务 | 优先级 | 类别 | 工坊 ID | Mod | 证据 | 建议动作 | 状态 |
|------|--------|------|---------|-----|------|----------|------|
| T-0001 | P0 | 版本/前置 | 全局/待定位 | 待定位 | L3583: [Error  :MCSExtraTools] Could not load type of field 'MaiJiu.MCS.Pet.PetManager.SpineConfig:<信息面板>k__BackingField' (1) due to: Could not resolve type with token 0100005f ... | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0002 | P0 | 冲突/插件加载 | 2824845357 | Next - Mod前置框架 0.9.1 | 无法读取 .NET 元数据：<WORKSHOP>\2824845357\plugins\NextLib\xlua.dll (不是 .NET 程序集（缺少 CLI 头）) | 先备份；按 GUID/程序集名核对前置与重复项，消除审计错误后重启复测。 | pending |
| T-0003 | P0 | 冲突/重复 DLL | 2830211617 | 更多实用工具（奶油的前置库） | 活动 plugins 中有 2 个同名 DLL 候选：mcsextratools.dll；SHA-256 2830211617 更多实用工具（奶油的前置库） aa1cba48d686 \| 3022469099 【攸宁】收徒系统&夺舍重修 6e2a36409123。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0004 | P0 | 版本/前置 | 2830216834 | 灵舟移速修改 | L4123: [Error  :      Next] System.Exception: Unknown mod setting type: Dropdown | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0005 | P0 | 冲突/插件加载 | 2830415674 | 月寧的魔道扩展 | 无法读取 .NET 元数据：<WORKSHOP>\2830415674\plugins\Library\KCodeLib.dll (不是 .NET 程序集（缺少 CLI 头）) | 先备份；按 GUID/程序集名核对前置与重复项，消除审计错误后重启复测。 | pending |
| T-0006 | P0 | 冲突/插件加载 | 2838215105 | 觅长生世界拓展 | 无法读取 .NET 元数据：<WORKSHOP>\2838215105\plugins\MCSWorldExpandData\Core\Core0.dll (不是有效的 PE/DOS 文件) | 先备份；按 GUID/程序集名核对前置与重复项，消除审计错误后重启复测。 | pending |
| T-0007 | P0 | 冲突/插件加载 | 2838215105 | 觅长生世界拓展 | 无法读取 .NET 元数据：<WORKSHOP>\2838215105\plugins\MCSWorldExpandData\Core\Core1.dll (不是有效的 PE/DOS 文件) | 先备份；按 GUID/程序集名核对前置与重复项，消除审计错误后重启复测。 | pending |
| T-0008 | P0 | 版本/前置 | 2920911522 | 荒天帝传承——功法《他化自在大法》 | L4299: [Error  :      Next] System.Exception: Unknown mod setting type: Custom | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0009 | P0 | 冲突/重复 DLL | 2921046709 | NextMoreCommand | 活动 plugins 中有 2 个同名 DLL 候选：nextmorecommand.dll；SHA-256 2921046709 NextMoreCommand 0dc5c1a4522d \| 3022469099 【攸宁】收徒系统&夺舍重修 d4091029cc5d。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0010 | P0 | 版本/前置 | 2934180563 | NPC跟随mod | L4375: [Error  :      Next] System.Exception: Unknown mod setting type: Toggle | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0011 | P0 | 冲突/重复 DLL | 2946826370 | 微风的工具库 | 活动 plugins 中有 2 个同名 DLL 候选：vtools.dll；SHA-256 2946826370 微风的工具库 eb96a6e8db93 \| 3022469099 【攸宁】收徒系统&夺舍重修 eb96a6e8db93。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0012 | P0 | 版本/前置 | 2950886963 | 战斗情绪系统 | L4445: [Error  :      Next] System.Exception: Unknown mod setting type: Toggle | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0013 | P0 | 版本/前置 | 2959027287 | 五行冰剑流 | L4485: [Error  :      Next] System.Exception: Unknown mod setting type: Dropdown | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0014 | P0 | 冲突/插件加载 | 2959861130 | 月寧的全流派增强扩展 | <WORKSHOP>\2959861130\plugins\MCSQuanLiuPai.dll 声明与 MaiJiu.MCS.Pet 不兼容，但两者均已安装 | 先备份；按 GUID/程序集名核对前置与重复项，消除审计错误后重启复测。 | pending |
| T-0015 | P0 | 版本/前置 | 2959861130 | 月寧的全流派增强扩展 | L4517: [Error  :      Next] System.Exception: Unknown mod setting type: Toggle | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0016 | P0 | 版本/前置 | 2968233692 | 【灵界】v4.1.8 | L8237: [Error  :      Next]     SkySwordKill.Next.Mod.ModLoadException: 文件 <WORKSHOP>\2968233692\plugins\Next\mod灵界/Data\FuBenJsonData\10281\RandomMap.json 解析失败 ---> System.Null... | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0017 | P0 | 版本/前置 | 2974045833 | 剑修但神识流 | L4569: [Error  :      Next] System.Exception: Unknown mod setting type: Toggle | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0018 | P0 | 冲突/重复 DLL | 2975033056 | NPC教导框架 | 活动 plugins 中有 2 个同名 DLL 候选：npcteach.dll；SHA-256 2975033056 NPC教导框架 e51f4064c16c \| 3022469099 【攸宁】收徒系统&夺舍重修 e51f4064c16c。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0019 | P0 | 冲突/重复 DLL | 2989270221 | 洪荒工具库 | 活动 plugins 中有 2 个同名 DLL 候选：elementalmastery.dll；SHA-256 2989270221 洪荒工具库 e3803bde6f3d \| 3018994631 埋久工具库 4029d275d43d。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0020 | P0 | 冲突/重复 DLL | 2989270221 | 洪荒工具库 | 活动 plugins 中有 3 个同名 DLL 候选：hh_maijiu.dll；SHA-256 2989270221 洪荒工具库 19d8051fd6c8 \| 3018994631 埋久工具库 016e06795b4f \| 3022469099 【攸宁】收徒系统&夺舍重修 248bfe09f7b2。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0021 | P0 | 冲突/重复 DLL | 3018994631 | 埋久工具库 | 活动 plugins 中有 2 个同名 DLL 候选：elementalmastery.dll；SHA-256 2989270221 洪荒工具库 e3803bde6f3d \| 3018994631 埋久工具库 4029d275d43d。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0022 | P0 | 冲突/重复 DLL | 3018994631 | 埋久工具库 | 活动 plugins 中有 3 个同名 DLL 候选：hh_maijiu.dll；SHA-256 2989270221 洪荒工具库 19d8051fd6c8 \| 3018994631 埋久工具库 016e06795b4f \| 3022469099 【攸宁】收徒系统&夺舍重修 248bfe09f7b2。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0023 | P0 | 冲突/重复 DLL | 3022469099 | 【攸宁】收徒系统&夺舍重修 | 活动 plugins 中有 3 个同名 DLL 候选：hh_maijiu.dll；SHA-256 2989270221 洪荒工具库 19d8051fd6c8 \| 3018994631 埋久工具库 016e06795b4f \| 3022469099 【攸宁】收徒系统&夺舍重修 248bfe09f7b2。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0024 | P0 | 冲突/重复 DLL | 3022469099 | 【攸宁】收徒系统&夺舍重修 | 活动 plugins 中有 2 个同名 DLL 候选：mcsextratools.dll；SHA-256 2830211617 更多实用工具（奶油的前置库） aa1cba48d686 \| 3022469099 【攸宁】收徒系统&夺舍重修 6e2a36409123。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0025 | P0 | 冲突/重复 DLL | 3022469099 | 【攸宁】收徒系统&夺舍重修 | 活动 plugins 中有 2 个同名 DLL 候选：nextmorecommand.dll；SHA-256 2921046709 NextMoreCommand 0dc5c1a4522d \| 3022469099 【攸宁】收徒系统&夺舍重修 d4091029cc5d。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0026 | P0 | 冲突/重复 DLL | 3022469099 | 【攸宁】收徒系统&夺舍重修 | 活动 plugins 中有 2 个同名 DLL 候选：npcteach.dll；SHA-256 2975033056 NPC教导框架 e51f4064c16c \| 3022469099 【攸宁】收徒系统&夺舍重修 e51f4064c16c。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0027 | P0 | 冲突/重复 DLL | 3022469099 | 【攸宁】收徒系统&夺舍重修 | 活动 plugins 中有 2 个同名 DLL 候选：vtools.dll；SHA-256 2946826370 微风的工具库 eb96a6e8db93 \| 3022469099 【攸宁】收徒系统&夺舍重修 eb96a6e8db93。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0028 | P0 | 版本/前置 | 3033711351 | 自定义动态立绘 | L3567: [Error  :MCSExtraTools] Could not load type of field 'MaiJiu.MCS.MJSpine.IndexData:<位置>k__BackingField' (0) due to: Could not resolve type with token 0100002e (from typer... | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0029 | P0 | 版本/前置 | 3091540214 | Pet-灵兽框架v0.1.7 | L3581: [Error  :MCSExtraTools] Could not load type of field 'MaiJiu.MCS.Pet.Scene.MJMove:MJMoveDir' (0) due to: Could not resolve type with token 0100003b (from typeref, class/a... | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0030 | P0 | 版本/前置 | 3482535732 | 九州巡礼[测试版] | L3621: [Error  :MCSExtraTools] Could not load type of field 'top.Isteyft.MCS.JiuZhou.Scene.AllMapComponent:reachEvent' (16) due to: Could not resolve type with token 01000058 (f... | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0031 | P0 | 版本/前置 | 3482535732 | 九州巡礼[测试版] | L10608: [Error  :      Next]     SkySwordKill.Next.Mod.ModLoadException: 文件 <WORKSHOP>\3482535732\plugins\Next\mod九州/Data\FuBenJsonData\32000\RandomMap.json 解析失败 ---> System.Nul... | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0032 | P0 | 版本/前置 | 3582099627 | 多人战斗拓展v1.0.2 | L3574: [Error  :MCSExtraTools] Could not load type of field 'MaiJiu.MCS.MoreFight.Patch.UIHeadPanelPatch:TeamUI' (0) due to: Could not resolve type with token 0100009f (from typ... | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0033 | P0 | 版本/前置 | 3582099627 | 多人战斗拓展v1.0.2 | L11059: [Error  :      Next]     SkySwordKill.Next.Mod.ModLoadException: 文件 <WORKSHOP>\3582099627\plugins\Next\mod多人战斗拓展/Data\FuBenJsonData\10181\RandomMap.json 解析失败 ---> System... | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0034 | P0 | 冲突/插件加载 | 3652574329 | 自动论道 v3.1.1 | 无法读取 .NET 元数据：<WORKSHOP>\3652574329\plugins\AutoLunDao.Native.dll (不是 .NET 程序集（缺少 CLI 头）) | 先备份；按 GUID/程序集名核对前置与重复项，消除审计错误后重启复测。 | pending |
| T-0035 | P0 | 冲突/插件加载 | 3777976955 | 更友好的炼丹（游戏狂人复刻修复版） | 重复插件 GUID cn.shabywu.michangsheng.friendlyliandan.replica：更友好的炼丹（复刻修复版） v1.1.0 (<WORKSHOP>\3777976955\plugins\FriendlyLianDanReplica.dll) \| 更友好的炼丹（复刻修复版） v1.1.0 (<WORKSHOP>\377... | 先备份；按 GUID/程序集名核对前置与重复项，消除审计错误后重启复测。 | pending |
| T-0036 | P0 | 冲突/插件加载 | 3823251529 | 更丰富的NPC行动 | 重复插件 GUID local.michangsheng.npccraft：NPC协助炼器 v1.4.9 (<WORKSHOP>\3823251529\plugins\NpcCraft.dll) \| NPC协助炼器 v1.4.6-pre (<WORKSHOP>\3823251529\plugins\待删除\NpcCraft_prev_146pre.d... | 先备份；按 GUID/程序集名核对前置与重复项，消除审计错误后重启复测。 | pending |
| T-0037 | P0 | 版本/前置 | 3828916331 | 更多装备栏器道版 | L4961: [Error  :      Next] System.Exception: Unknown mod setting type: Toggle | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0038 | P1 | 冲突 | 全局/待定位 | 待定位 | L40: [Error  :   BepInEx] Could not load [MCSQuanLiuPaiData 1.0.0] because it is incompatible with: MaiJiu.MCS.Pet | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0039 | P1 | 冲突 | 全局/待定位 | 待定位 | L640: [Error  :  HarmonyX] Failed to patch void KBEngine.Avatar::addItem(int itemID, int Count, JSONObject _seid, bool ShowText): System.Exception: Parameter __args does not con... | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0040 | P1 | 前置/依赖 | 全局/待定位 | 待定位 | L2402: [Error  :   BepInEx] Could not load [UnsubscribeNextMoreCommandOld 1.0.0] because it has missing dependencies: skyswordkill.plugin.NextMoreCommand | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0041 | P1 | 失效/加载 | 全局/待定位 | 待定位 | L3488: [Error  :XinYuYueTools] XinYuYueTools 加载 | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0042 | P1 | 闪退/异常 | 全局/待定位 | 待定位 | L648: [Error  :   等价交换转化桌] 部分补丁注入异常，但快捷键功能依然受保护保持可用: IL Compile Error (unknown location) L3587: [Error  :MCSExtraTools] Invalid type MaiJiu.MCS.Pet.PetManager.SpineConfig for in... | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0043 | P1 | 元数据/解析 | 2825503994 | 370点悟道点上限，更高效的论道 | Next 配置损坏: plugins\Next\mod370点悟道点上限-论道消耗降低-灵感区间调整\modConfig.json | 备份后检查 Mod.bin/Next 配置；保留原始文件并用扫描器复验。 | pending |
| T-0044 | P1 | 前置/依赖 | 2825516274 | 显示npc修为进度 | 插件路径含非 ASCII 字符，可能触发 BepInEx/Harmony 路径问题：<WORKSHOP>\2825516274\plugins\显示npc修为.dll | 先备份；按 GUID/程序集名核对前置与重复项，消除审计错误后重启复测。 | pending |
| T-0045 | P1 | 元数据/解析 | 2825527330 | 论道提升关系和属性 | Next 配置损坏: plugins\Next\mod道祖系统\modConfig.json | 备份后检查 Mod.bin/Next 配置；保留原始文件并用扫描器复验。 | pending |
| T-0046 | P1 | 前置/依赖 | 2825527330 | 论道提升关系和属性 | 插件路径含非 ASCII 字符，可能触发 BepInEx/Harmony 路径问题：<WORKSHOP>\2825527330\plugins\Next\mod道祖系统\道祖系统.dll | 先备份；按 GUID/程序集名核对前置与重复项，消除审计错误后重启复测。 | pending |
| T-0047 | P1 | 前置/依赖 | 2830415674 | 月寧的魔道扩展 | <WORKSHOP>\2830415674\plugins\MCSMoDaoData.dll 引用的程序集 Cmile_96_D71E99D002 未在 plugins/core/Managed 中找到 | 先备份；按 GUID/程序集名核对前置与重复项，消除审计错误后重启复测。 | pending |
| T-0048 | P1 | 失效/加载 | 2838215105 | 觅长生世界拓展 | L3562: [Error  :MCSExtraTools] 觅长生世界拓展初始化物品吸收效果失败！ | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0049 | P1 | 前置/依赖 | 2844206862 | 魔道妖女扩展 | <WORKSHOP>\2844206862\plugins\MCSYaoNvData.dll 引用的程序集 Cmile_96_21B9789B45 未在 plugins/core/Managed 中找到 | 先备份；按 GUID/程序集名核对前置与重复项，消除审计错误后重启复测。 | pending |
| T-0050 | P1 | 冲突/重复 DLL | 2848111352 | 宗门固定丹药法宝收购商人 | 活动 plugins 中有 3 个同名 DLL 候选：factiontrader.dll；SHA-256 2848111352 宗门固定丹药法宝收购商人 fd0b5799a927 \| 3170349168 灵药堂驻门派丹药回收商 fd0b5799a927 \| 3448605471 固定回收商人 fd0b5799a927。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0051 | P1 | 冲突/重复 DLL | 2857164858 | 快速跳过简单战斗 | 活动 plugins 中有 2 个同名 DLL 候选：skipcombat.dll；SHA-256 2857164858 快速跳过简单战斗 bd920ac1b8de \| 3448769665 刷怪战斗组合包 bd920ac1b8de。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0052 | P1 | 元数据/解析 | 2858015244 | 背包优化 | mod.bin 的 PublishedFileId=2858015270 与文件夹 ID=2858015244 不一致 | 备份后检查 Mod.bin/Next 配置；保留原始文件并用扫描器复验。 | pending |
| T-0053 | P1 | 前置/依赖 | 2862782448 | 觅长生内置修改器 2.3 | <WORKSHOP>\2862782448\plugins\ScriptTrainer.dll 引用的程序集 UnityEngine.InputLegacyModule 未在 plugins/core/Managed 中找到 | 先备份；按 GUID/程序集名核对前置与重复项，消除审计错误后重启复测。 | pending |
| T-0054 | P1 | 冲突/重复 DLL | 2883809994 | 装备更多辅修功法 | 活动 plugins 中有 2 个同名 DLL 候选：morestaticskills.dll；SHA-256 2883809994 装备更多辅修功法 f5ccabcad94b \| 2885071100 间接装备更多功法 f5ccabcad94b。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0055 | P1 | 冲突/重复 DLL | 2885071100 | 间接装备更多功法 | 活动 plugins 中有 2 个同名 DLL 候选：morestaticskills.dll；SHA-256 2883809994 装备更多辅修功法 f5ccabcad94b \| 2885071100 间接装备更多功法 f5ccabcad94b。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0056 | P1 | 前置/依赖 | 2886452861 | F10一键寻人 | 插件路径含非 ASCII 字符，可能触发 BepInEx/Harmony 路径问题：<WORKSHOP>\2886452861\plugins\F10一键寻人.dll | 先备份；按 GUID/程序集名核对前置与重复项，消除审计错误后重启复测。 | pending |
| T-0057 | P1 | 冲突/重复 DLL | 2906651142 | 自定义双修动画增强版18X（原作者宵夜） | 活动 plugins 中有 4 个同名 DLL 候选：customshuangxiuplus.dll；SHA-256 2906651142 自定义双修动画增强版18X（原作者宵夜） 157f752a062d \| 2924894116 更炸裂的双修 157f752a062d \| 3059028675 不双修就去世大型DLC联动之双修mod 157f7... | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0058 | P1 | 冲突/重复 DLL | 2920812604 | 刺杀NPC不掉声望 | 活动 plugins 中有 2 个同名 DLL 候选：assassin.dll；SHA-256 2920812604 刺杀NPC不掉声望 6e3986f6efa5 \| 3448769665 刷怪战斗组合包 6e3986f6efa5。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0059 | P1 | 前置/依赖 | 2921046709 | NextMoreCommand | <WORKSHOP>\2921046709\plugins\UnsubscribeNextMoreCommandOld.dll 声明的依赖 skyswordkill.plugin.NextMoreCommand 未在 plugins 中找到；可能是可选依赖或前置位于其他目录 | 先备份；按 GUID/程序集名核对前置与重复项，消除审计错误后重启复测。 | pending |
| T-0060 | P1 | 元数据/解析 | 2922806508 | 门派俸禄平衡 | Next 配置损坏: plugins\Next\mod门派俸禄平衡\modConfig.json | 备份后检查 Mod.bin/Next 配置；保留原始文件并用扫描器复验。 | pending |
| T-0061 | P1 | 前置/依赖 | 2924821574 | 【身临其境换装系统】-主体 | 2924821574 【身临其境换装系统】-主体 声明依赖工坊 2927276201，但本地未安装。 | 在 Steam 工坊核对并订阅该前置；若已下架，先禁用依赖它的 Mod。 | pending |
| T-0062 | P1 | 冲突/重复 DLL | 2924894116 | 更炸裂的双修 | 活动 plugins 中有 4 个同名 DLL 候选：customshuangxiuplus.dll；SHA-256 2906651142 自定义双修动画增强版18X（原作者宵夜） 157f752a062d \| 2924894116 更炸裂的双修 157f752a062d \| 3059028675 不双修就去世大型DLC联动之双修mod 157f7... | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0063 | P1 | 冲突/重复 DLL | 2925495407 | 打野怪获得声望 | 活动 plugins 中有 2 个同名 DLL 候选：extrashengwang.dll；SHA-256 2925495407 打野怪获得声望 bf53f79d348a \| 3448769665 刷怪战斗组合包 bf53f79d348a。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0064 | P1 | 前置/依赖 | 2937251495 | 奇遇扩展-目标100个（目前*个） | 2937251495 奇遇扩展-目标100个（目前*个） 声明依赖工坊 3724252960，但本地未安装。 | 在 Steam 工坊核对并订阅该前置；若已下架，先禁用依赖它的 Mod。 | pending |
| T-0065 | P1 | 冲突/重复 DLL | 2939886216 | 联机摆摊论道Chating Online | 活动 plugins 中有 3 个同名 DLL 候选：i18n.cjk.dll；SHA-256 2939886216 联机摆摊论道Chating Online 4529c77cba56 \| 3788037851 【凡人原声带】音乐替换or示例 4529c77cba56 \| 3800759391 仙界 4529c77cba56。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0066 | P1 | 冲突/重复 DLL | 2939886216 | 联机摆摊论道Chating Online | 活动 plugins 中有 3 个同名 DLL 候选：i18n.dll；SHA-256 2939886216 联机摆摊论道Chating Online b81493e5c216 \| 3788037851 【凡人原声带】音乐替换or示例 b81493e5c216 \| 3800759391 仙界 b81493e5c216。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0067 | P1 | 冲突/重复 DLL | 2939886216 | 联机摆摊论道Chating Online | 活动 plugins 中有 3 个同名 DLL 候选：litjson.dll；SHA-256 2939886216 联机摆摊论道Chating Online fc1fd2520b95 \| 3788037851 【凡人原声带】音乐替换or示例 6404a79bcd65 \| 3800759391 仙界 6404a79bcd65。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0068 | P1 | 前置/依赖 | 2942114468 | 道家控符术 | 2942114468 道家控符术 声明依赖工坊 2862679721，但本地未安装。 | 在 Steam 工坊核对并订阅该前置；若已下架，先禁用依赖它的 Mod。 | pending |
| T-0069 | P1 | 元数据/解析 | 2943145909 | 更多可交互角色 | Next 配置损坏: plugins\Next\mod剑通碧落\Config\modConfig.json | 备份后检查 Mod.bin/Next 配置；保留原始文件并用扫描器复验。 | pending |
| T-0070 | P1 | 元数据/解析 | 2943145909 | 更多可交互角色 | Next 配置损坏: plugins\Next\mod吞云\Config\modConfig.json | 备份后检查 Mod.bin/Next 配置；保留原始文件并用扫描器复验。 | pending |
| T-0071 | P1 | 元数据/解析 | 2943145909 | 更多可交互角色 | Next 配置损坏: plugins\Next\mod钟焰\Config\modConfig.json | 备份后检查 Mod.bin/Next 配置；保留原始文件并用扫描器复验。 | pending |
| T-0072 | P1 | 元数据/解析 | 2943145909 | 更多可交互角色 | Next 配置损坏: plugins\Next\mod阴冥海\Config\modConfig.json | 备份后检查 Mod.bin/Next 配置；保留原始文件并用扫描器复验。 | pending |
| T-0073 | P1 | 元数据/解析 | 2943145909 | 更多可交互角色 | Next 配置损坏: plugins\Next\mod龙族\Config\modConfig.json | 备份后检查 Mod.bin/Next 配置；保留原始文件并用扫描器复验。 | pending |
| T-0074 | P1 | 元数据/解析 | 2959903052 | 自动检测订阅前置Mod | mod.bin 的 PublishedFileId=2959903062 与文件夹 ID=2959903052 不一致 | 备份后检查 Mod.bin/Next 配置；保留原始文件并用扫描器复验。 | pending |
| T-0075 | P1 | 闪退/异常 | 2968233692 | 【灵界】v4.1.8 | L8235: [Error  :      Next]     加载mod 数据出错！Mod名：2968233692 ；目录：<WORKSHOP>\2968233692\plugins\Next\mod灵界 | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0076 | P1 | 元数据/解析 | 2970719288 | 洞府增强 | Next 配置损坏: plugins\Next\mod洞府增强\modConfig.json | 备份后检查 Mod.bin/Next 配置；保留原始文件并用扫描器复验。 | pending |
| T-0077 | P1 | 失效/加载 | 3033711351 | 自定义动态立绘 | L3562: [Error  :MCSExtraTools] 觅长生世界拓展初始化物品吸收效果失败！ | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0078 | P1 | 失效/加载 | 3033711351 | 自定义动态立绘 | L3564: [Error  :MCSExtraTools] 自动反射初始化出现问题，目标程序集信息：MaiJiu.MCS.MJSpine, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null，路径：<WORKSHOP>\3033711351\plugins\MaiJiu.MCS.MJSpine.... | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0079 | P1 | 闪退/异常 | 3033711351 | 自定义动态立绘 | L3565: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown. L3592: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown. L3634: ... | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0080 | P1 | 闪退/异常 | 3033711351 | 自定义动态立绘 | L3565: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown. L3592: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown. L3634: ... | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0081 | P1 | 冲突/重复 DLL | 3059028675 | 不双修就去世大型DLC联动之双修mod | 活动 plugins 中有 4 个同名 DLL 候选：customshuangxiuplus.dll；SHA-256 2906651142 自定义双修动画增强版18X（原作者宵夜） 157f752a062d \| 2924894116 更炸裂的双修 157f752a062d \| 3059028675 不双修就去世大型DLC联动之双修mod 157f7... | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0082 | P1 | 冲突/重复 DLL | 3090843027 | 羲和的异世来客【测试版2.0】 | 活动 plugins 中有 2 个同名 DLL 候选：lianqiextend.dll；SHA-256 3090843027 羲和的异世来客【测试版2.0】 ea76710985c3 \| 3319712174 炼器扩展-灵纹及器型 (0.2.2) fdbde72c766d。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0083 | P1 | 失效/加载 | 3091540214 | Pet-灵兽框架v0.1.7 | L3576: [Error  :MCSExtraTools] 觅长生世界拓展初始化物品吸收效果失败！ L3578: [Error  :MCSExtraTools] 自动反射初始化出现问题，目标程序集信息：PetSystem, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null，路径：<WORKSH... | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0084 | P1 | 闪退/异常 | 3091540214 | Pet-灵兽框架v0.1.7 | L3579: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown. L3606: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown. L3648: ... | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0085 | P1 | 闪退/异常 | 3091540214 | Pet-灵兽框架v0.1.7 | L3579: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown. L3606: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown. L3648: ... | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0086 | P1 | 前置/依赖 | 3168757634 | 自由世界拓展系列--冥府途径 | 3168757634 自由世界拓展系列--冥府途径 声明依赖工坊 3161992612，但本地未安装。 | 在 Steam 工坊核对并订阅该前置；若已下架，先禁用依赖它的 Mod。 | pending |
| T-0087 | P1 | 前置/依赖 | 3168757634 | 自由世界拓展系列--冥府途径 | 3168757634 自由世界拓展系列--冥府途径 声明依赖工坊 3161995562，但本地未安装。 | 在 Steam 工坊核对并订阅该前置；若已下架，先禁用依赖它的 Mod。 | pending |
| T-0088 | P1 | 前置/依赖 | 3168757634 | 自由世界拓展系列--冥府途径 | 3168757634 自由世界拓展系列--冥府途径 声明依赖工坊 3161997970，但本地未安装。 | 在 Steam 工坊核对并订阅该前置；若已下架，先禁用依赖它的 Mod。 | pending |
| T-0089 | P1 | 冲突/重复 DLL | 3170349168 | 灵药堂驻门派丹药回收商 | 活动 plugins 中有 3 个同名 DLL 候选：factiontrader.dll；SHA-256 2848111352 宗门固定丹药法宝收购商人 fd0b5799a927 \| 3170349168 灵药堂驻门派丹药回收商 fd0b5799a927 \| 3448605471 固定回收商人 fd0b5799a927。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0090 | P1 | 前置/依赖 | 3208743147 | 自由世界拓展系列--雷劫化身 | 3208743147 自由世界拓展系列--雷劫化身 声明依赖工坊 3161997970，但本地未安装。 | 在 Steam 工坊核对并订阅该前置；若已下架，先禁用依赖它的 Mod。 | pending |
| T-0091 | P1 | 数据/JSON | 3307786999 | NPC突破福泽 | L4739: [Error  :      Next] Newtonsoft.Json.JsonReaderException: Input string '...' is not a valid number. Path 'Settings[0]', line 6, position 21. | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0092 | P1 | 元数据/解析 | 3310238506 | 不同境界每回合吸收灵气数量调整mod | Next 配置损坏: plugins\Next\mod不同境界初始灵气调整\Config\modConfig.json | 备份后检查 Mod.bin/Next 配置；保留原始文件并用扫描器复验。 | pending |
| T-0093 | P1 | 冲突/重复 DLL | 3319712174 | 炼器扩展-灵纹及器型 (0.2.2) | 活动 plugins 中有 2 个同名 DLL 候选：lianqiextend.dll；SHA-256 3090843027 羲和的异世来客【测试版2.0】 ea76710985c3 \| 3319712174 炼器扩展-灵纹及器型 (0.2.2) fdbde72c766d。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0094 | P1 | 冲突/重复 DLL | 3334914771 | 【合理优化】超高质量的双修增强【重发】 | 活动 plugins 中有 4 个同名 DLL 候选：customshuangxiuplus.dll；SHA-256 2906651142 自定义双修动画增强版18X（原作者宵夜） 157f752a062d \| 2924894116 更炸裂的双修 157f752a062d \| 3059028675 不双修就去世大型DLC联动之双修mod 157f7... | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0095 | P1 | 前置/依赖 | 3335773793 | 多mod兼容 | <WORKSHOP>\3335773793\plugins\ModPatches.dll 引用的程序集 QXScene 未在 plugins/core/Managed 中找到 | 先备份；按 GUID/程序集名核对前置与重复项，消除审计错误后重启复测。 | pending |
| T-0096 | P1 | 前置/依赖 | 3335773793 | 多mod兼容 | <WORKSHOP>\3335773793\plugins\ModPatches.dll 引用的程序集 [MxM]Slow Time 未在 plugins/core/Managed 中找到 | 先备份；按 GUID/程序集名核对前置与重复项，消除审计错误后重启复测。 | pending |
| T-0097 | P1 | 前置/依赖 | 3335773793 | 多mod兼容 | <WORKSHOP>\3335773793\plugins\ModPatches.dll 引用的程序集 UnityExplorer.BIE5.Mono 未在 plugins/core/Managed 中找到 | 先备份；按 GUID/程序集名核对前置与重复项，消除审计错误后重启复测。 | pending |
| T-0098 | P1 | 冲突/重复 DLL | 3448605471 | 固定回收商人 | 活动 plugins 中有 3 个同名 DLL 候选：factiontrader.dll；SHA-256 2848111352 宗门固定丹药法宝收购商人 fd0b5799a927 \| 3170349168 灵药堂驻门派丹药回收商 fd0b5799a927 \| 3448605471 固定回收商人 fd0b5799a927。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0099 | P1 | 元数据/解析 | 3448769665 | 刷怪战斗组合包 | Next 配置损坏: plugins\Next\mod刷怪战斗类\Modconfig.json | 备份后检查 Mod.bin/Next 配置；保留原始文件并用扫描器复验。 | pending |
| T-0100 | P1 | 冲突/重复 DLL | 3448769665 | 刷怪战斗组合包 | 活动 plugins 中有 2 个同名 DLL 候选：assassin.dll；SHA-256 2920812604 刺杀NPC不掉声望 6e3986f6efa5 \| 3448769665 刷怪战斗组合包 6e3986f6efa5。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0101 | P1 | 冲突/重复 DLL | 3448769665 | 刷怪战斗组合包 | 活动 plugins 中有 2 个同名 DLL 候选：extrashengwang.dll；SHA-256 2925495407 打野怪获得声望 bf53f79d348a \| 3448769665 刷怪战斗组合包 bf53f79d348a。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0102 | P1 | 冲突/重复 DLL | 3448769665 | 刷怪战斗组合包 | 活动 plugins 中有 2 个同名 DLL 候选：skipcombat.dll；SHA-256 2857164858 快速跳过简单战斗 bd920ac1b8de \| 3448769665 刷怪战斗组合包 bd920ac1b8de。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0103 | P1 | 前置/依赖 | 3454649680 | 九洲府V0.0.1 | 3454649680 九洲府V0.0.1 声明依赖工坊 3454330949，但本地未安装。 | 在 Steam 工坊核对并订阅该前置；若已下架，先禁用依赖它的 Mod。 | pending |
| T-0104 | P1 | 失效/加载 | 3482535732 | 九州巡礼[测试版] | L3616: [Error  :MCSExtraTools] 觅长生世界拓展初始化NPC物品吸收效果失败！ L3618: [Error  :MCSExtraTools] 自动反射初始化出现问题，目标程序集信息：JiuZhou, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null，路径：<WORKS... | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0105 | P1 | 闪退/异常 | 3482535732 | 九州巡礼[测试版] | L10606: [Error  :      Next]     加载mod 数据出错！Mod名：3482535732 ；目录：<WORKSHOP>\3482535732\plugins\Next\mod九州 L10722: [Error  :      Next]     加载mod 数据出错！Mod名：3482535732 ；目录：<WORKSHO... | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0106 | P1 | 闪退/异常 | 3482535732 | 九州巡礼[测试版] | L3619: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown. L3661: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown. | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0107 | P1 | 闪退/异常 | 3482535732 | 九州巡礼[测试版] | L3619: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown. L3661: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown. | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0108 | P1 | 失效/加载 | 3582099627 | 多人战斗拓展v1.0.2 | L3569: [Error  :MCSExtraTools] 觅长生世界拓展初始化物品吸收效果失败！ L3571: [Error  :MCSExtraTools] 自动反射初始化出现问题，目标程序集信息：MaiJiu.MCS.MoreFight, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null... | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0109 | P1 | 闪退/异常 | 3582099627 | 多人战斗拓展v1.0.2 | L11057: [Error  :      Next]     加载mod 数据出错！Mod名：3582099627 ；目录：<WORKSHOP>\3582099627\plugins\Next\mod多人战斗拓展 | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0110 | P1 | 闪退/异常 | 3582099627 | 多人战斗拓展v1.0.2 | L3572: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown. L3599: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown. L3641: ... | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0111 | P1 | 闪退/异常 | 3582099627 | 多人战斗拓展v1.0.2 | L3572: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown. L3599: Exception of type 'System.Reflection.ReflectionTypeLoadException' was thrown. L3641: ... | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0112 | P1 | 前置/依赖 | 3703869643 | 告示收购物品标记、兴趣物品标记 | 插件路径含非 ASCII 字符，可能触发 BepInEx/Harmony 路径问题：<WORKSHOP>\3703869643\plugins\觅长生告示委托任务物品标记.dll | 先备份；按 GUID/程序集名核对前置与重复项，消除审计错误后重启复测。 | pending |
| T-0113 | P1 | 前置/依赖 | 3764012494 | Gal风多人对话 | <WORKSHOP>\3764012494\plugins\MultiSay_JToolsBridge.dll 声明的依赖 2951535735 未在 plugins 中找到；可能是可选依赖或前置位于其他目录 | 先备份；按 GUID/程序集名核对前置与重复项，消除审计错误后重启复测。 | pending |
| T-0114 | P1 | 冲突/重复 DLL | 3788037851 | 【凡人原声带】音乐替换or示例 | 活动 plugins 中有 3 个同名 DLL 候选：i18n.cjk.dll；SHA-256 2939886216 联机摆摊论道Chating Online 4529c77cba56 \| 3788037851 【凡人原声带】音乐替换or示例 4529c77cba56 \| 3800759391 仙界 4529c77cba56。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0115 | P1 | 冲突/重复 DLL | 3788037851 | 【凡人原声带】音乐替换or示例 | 活动 plugins 中有 3 个同名 DLL 候选：i18n.dll；SHA-256 2939886216 联机摆摊论道Chating Online b81493e5c216 \| 3788037851 【凡人原声带】音乐替换or示例 b81493e5c216 \| 3800759391 仙界 b81493e5c216。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0116 | P1 | 冲突/重复 DLL | 3788037851 | 【凡人原声带】音乐替换or示例 | 活动 plugins 中有 3 个同名 DLL 候选：litjson.dll；SHA-256 2939886216 联机摆摊论道Chating Online fc1fd2520b95 \| 3788037851 【凡人原声带】音乐替换or示例 6404a79bcd65 \| 3800759391 仙界 6404a79bcd65。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0117 | P1 | 冲突/重复 DLL | 3800759391 | 仙界 | 活动 plugins 中有 3 个同名 DLL 候选：i18n.cjk.dll；SHA-256 2939886216 联机摆摊论道Chating Online 4529c77cba56 \| 3788037851 【凡人原声带】音乐替换or示例 4529c77cba56 \| 3800759391 仙界 4529c77cba56。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0118 | P1 | 冲突/重复 DLL | 3800759391 | 仙界 | 活动 plugins 中有 3 个同名 DLL 候选：i18n.dll；SHA-256 2939886216 联机摆摊论道Chating Online b81493e5c216 \| 3788037851 【凡人原声带】音乐替换or示例 b81493e5c216 \| 3800759391 仙界 b81493e5c216。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0119 | P1 | 冲突/重复 DLL | 3800759391 | 仙界 | 活动 plugins 中有 3 个同名 DLL 候选：litjson.dll；SHA-256 2939886216 联机摆摊论道Chating Online fc1fd2520b95 \| 3788037851 【凡人原声带】音乐替换or示例 6404a79bcd65 \| 3800759391 仙界 6404a79bcd65。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0120 | P1 | 冲突/重复 DLL | 3823251529 | 更丰富的NPC行动 | 活动 plugins 中有 2 个同名 DLL 候选：immortalnpcskills.dll；SHA-256 3823251529 更丰富的NPC行动 d521dac70813 \| 3823256836 让灵界融进仙界 4912ab218067。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0121 | P1 | 冲突/重复 DLL | 3823251529 | 更丰富的NPC行动 | 活动 plugins 中有 2 个同名 DLL 候选：xianjieactioninfo.dll；SHA-256 3823251529 更丰富的NPC行动 de7444698a34 \| 3823256836 让灵界融进仙界 de7444698a34。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0122 | P1 | 冲突/重复 DLL | 3823251529 | 更丰富的NPC行动 | 活动 plugins 中有 2 个同名 DLL 候选：xianticachefix.dll；SHA-256 3823251529 更丰富的NPC行动 fb8e2540d183 \| 3823256836 让灵界融进仙界 fb8e2540d183。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0123 | P1 | 前置/依赖 | 3823251529 | 更丰富的NPC行动 | 插件路径含非 ASCII 字符，可能触发 BepInEx/Harmony 路径问题：<WORKSHOP>\3823251529\plugins\待删除\NpcCraft_prev_146pre.dll | 先备份；按 GUID/程序集名核对前置与重复项，消除审计错误后重启复测。 | pending |
| T-0124 | P1 | 前置/依赖 | 3823251529 | 更丰富的NPC行动 | 插件路径含非 ASCII 字符，可能触发 BepInEx/Harmony 路径问题：<WORKSHOP>\3823251529\plugins\待删除\NpcCraft_prev_860e005a.dll | 先备份；按 GUID/程序集名核对前置与重复项，消除审计错误后重启复测。 | pending |
| T-0125 | P1 | 冲突/重复 DLL | 3823256836 | 让灵界融进仙界 | 活动 plugins 中有 2 个同名 DLL 候选：immortalnpcskills.dll；SHA-256 3823251529 更丰富的NPC行动 d521dac70813 \| 3823256836 让灵界融进仙界 4912ab218067。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0126 | P1 | 冲突/重复 DLL | 3823256836 | 让灵界融进仙界 | 活动 plugins 中有 2 个同名 DLL 候选：xianjieactioninfo.dll；SHA-256 3823251529 更丰富的NPC行动 de7444698a34 \| 3823256836 让灵界融进仙界 de7444698a34。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0127 | P1 | 冲突/重复 DLL | 3823256836 | 让灵界融进仙界 | 活动 plugins 中有 2 个同名 DLL 候选：xianticachefix.dll；SHA-256 3823251529 更丰富的NPC行动 fb8e2540d183 \| 3823256836 让灵界融进仙界 fb8e2540d183。 | 先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。 | pending |
| T-0128 | P1 | 前置/依赖 | 3838278687 | 万物编辑器（功法编辑器全新升级） | 插件路径含非 ASCII 字符，可能触发 BepInEx/Harmony 路径问题：<WORKSHOP>\3838278687\plugins\Next\mod万物编辑器\ShentongNumericEditor.dll | 先备份；按 GUID/程序集名核对前置与重复项，消除审计错误后重启复测。 | pending |
| T-0129 | P2 | 其他/诊断工具 | 全局/待定位 | 待定位 | L5053: [Error  :AutoCheckModIdConflict] 载入Mod【黑市商人】的ModIdData时出错 L5165: [Error  :AutoCheckModIdConflict] 载入Mod【异火传说】的ModIdData时出错 L5189: [Error  :AutoCheckModIdConflict] 载入Mod【更... | 先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。 | pending |
| T-0130 | P2 | 数据/JSON（严格校验） | 2825503994 | 370点悟道点上限，更高效的论道 | <WORKSHOP>\2825503994\plugins\Next\mod370点悟道点上限-论道消耗降低-灵感区间调整\modConfig.json: JSON 解析失败: Invalid control character at | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0131 | P2 | 数据/JSON（严格校验） | 2825503994 | 370点悟道点上限，更高效的论道 | <WORKSHOP>\2825503994\plugins\Next\mod370点悟道点上限-论道消耗降低-灵感区间调整\WuDaoZhiData.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0132 | P2 | 数据/JSON（严格校验） | 2825527330 | 论道提升关系和属性 | <WORKSHOP>\2825527330\plugins\Next\mod道祖系统\modConfig.json: JSON 解析失败: Invalid control character at | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0133 | P2 | 数据/JSON（严格校验） | 2825644141 | 《御仙诀》 | <WORKSHOP>\2825644141\plugins\Next\mod御仙诀\BuffSeidJsonData\54.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0134 | P2 | 数据/JSON（严格校验） | 2825698752 | ※ 异界天魔 天赋 | <WORKSHOP>\2825698752\plugins\Next\mod异界天魔天赋\BuffJsonData\30000.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0135 | P2 | 数据/JSON（严格校验） | 2825698752 | ※ 异界天魔 天赋 | <WORKSHOP>\2825698752\plugins\Next\mod异界天魔天赋\BuffJsonData\30001.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0136 | P2 | 数据/JSON（严格校验） | 2825698752 | ※ 异界天魔 天赋 | <WORKSHOP>\2825698752\plugins\Next\mod异界天魔天赋\BuffJsonData\30002.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0137 | P2 | 数据/JSON（严格校验） | 2825698752 | ※ 异界天魔 天赋 | <WORKSHOP>\2825698752\plugins\Next\mod异界天魔天赋\BuffJsonData\30003.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0138 | P2 | 数据/JSON（严格校验） | 2825698752 | ※ 异界天魔 天赋 | <WORKSHOP>\2825698752\plugins\Next\mod异界天魔天赋\BuffJsonData\30004.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0139 | P2 | 数据/JSON（严格校验） | 2825748102 | 《五府煅元诀》_改 | <WORKSHOP>\2825748102\plugins\Next\mod五府煅元诀_改\StaticSkillSeidJsonData\1.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0140 | P2 | 数据/JSON（严格校验） | 2825753874 | 《九转游身剑》_改 | <WORKSHOP>\2825753874\plugins\Next\mod九转游身剑_改\SkillSeidJsonData\31.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0141 | P2 | 数据/JSON（严格校验） | 2826849208 | 加强雾系功法 | <WORKSHOP>\2826849208\plugins\Next\mod加强雾系功法\BackpackJsonData.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0142 | P2 | 数据/JSON（严格校验） | 2826849208 | 加强雾系功法 | <WORKSHOP>\2826849208\plugins\Next\mod加强雾系功法\BuffJsonData\80000.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0143 | P2 | 数据/JSON（严格校验） | 2826849208 | 加强雾系功法 | <WORKSHOP>\2826849208\plugins\Next\mod加强雾系功法\BuffJsonData\80001.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0144 | P2 | 数据/JSON（严格校验） | 2826849208 | 加强雾系功法 | <WORKSHOP>\2826849208\plugins\Next\mod加强雾系功法\ItemJsonData\80011.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0145 | P2 | 数据/JSON（严格校验） | 2826849208 | 加强雾系功法 | <WORKSHOP>\2826849208\plugins\Next\mod加强雾系功法\ItemsSeidJsonData\1.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0146 | P2 | 数据/JSON（严格校验） | 2830200537 | 阵法修改 | <WORKSHOP>\2830200537\plugins\Next\mod阵法大修v1.0\SkillSeidJsonData\3.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0147 | P2 | 数据/JSON（严格校验） | 2837482437 | 100%截杀掉落（物品+灵石） | <WORKSHOP>\2837482437\plugins\Next\mod完全掉落\DropInfoJsonData.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0148 | P2 | 数据/JSON（严格校验） | 2844206862 | 魔道妖女扩展 | <WORKSHOP>\2844206862\plugins\Next\mod魔道妖女\NData\DialogEvent\妖女-工具.json: 数值位置出现字符串 "..." | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0149 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\Data\AllMapShiJianOptionJsonData.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0150 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\Data\AvatarJsonData.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0151 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\Data\MapRandomJsonData.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0152 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\Data\ItemJsonData\45682.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0153 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\Data\ItemJsonData\45683.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0154 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\Data\ItemJsonData\45684.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0155 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\Data\ItemJsonData\45685.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0156 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\Data\ItemJsonData\45686.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0157 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\Data\ItemJsonData\45687.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0158 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\Data\ItemsSeidJsonData\4.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0159 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\Data\ItemsSeidJsonData\7.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0160 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\NData\CustomFace\星缘阁执事.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0161 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\NData\DialogEvent\sell.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0162 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\NData\DialogEvent\selltoman.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0163 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\NData\DialogEvent\selltowoman.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0164 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\NData\DialogEvent\开局战败.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0165 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\NData\DialogEvent\徐凡的其他世界片段.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0166 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\NData\DialogEvent\慕容颖的其他世界片段.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0167 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\NData\DialogEvent\打开身世回忆纸条.json: JSON 解析失败: Invalid control character at | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0168 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\NData\DialogEvent\星缘阁打工.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0169 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\NData\DialogEvent\星缘阁打工月结.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0170 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\NData\DialogEvent\星缘阁打工月结修为.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0171 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\NData\DialogEvent\星缘阁打工月结灵石.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0172 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\NData\DialogEvent\星缘阁打工月结礼物.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0173 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\NData\DialogEvent\星缘阁打工月结论道.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0174 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\NData\DialogEvent\林沐心的其他世界片段.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0175 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\NData\DialogEvent\洞府传送.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0176 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\NData\DialogEvent\玄伶仙子的其他世界片段.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0177 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\NData\DialogEvent\百里奇的其他世界片段.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0178 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\NData\DialogEvent\调戏星铃儿.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0179 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\NData\DialogEvent\魔女奇遇.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0180 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\NData\DialogTrigger\魔女奇遇触发.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0181 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\NData\FungusPatch\星缘阁执事FP.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0182 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\NData\FungusPatch\调戏星铃儿触发FP.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0183 | P2 | 数据/JSON（严格校验） | 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | <WORKSHOP>\2854135946\plugins\Next\mod赚取零花钱\NData\FungusPatch\魔女其他世界片段触发FP.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0184 | P2 | 数据/JSON（严格校验） | 2867377621 | 裁布大法好（瑟瑟）+私人管家（可安排采药 | <WORKSHOP>\2867377621\plugins\Next\mod采补Mod\NData\DialogEvent\姬你太美new.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0185 | P2 | 数据/JSON（严格校验） | 2895865126 | 五色华光 | <WORKSHOP>\2895865126\plugins\Next\mod四色华光\BuffSeidJsonData\81.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0186 | P2 | 数据/JSON（严格校验） | 2902477940 | 上古秘闻2.3 | <WORKSHOP>\2902477940\plugins\Next\MOD上古秘闻\BuffSeidJsonData\2.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0187 | P2 | 数据/JSON（严格校验） | 2902477940 | 上古秘闻2.3 | <WORKSHOP>\2902477940\plugins\Next\MOD上古秘闻\BuffSeidJsonData\3.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0188 | P2 | 数据/JSON（严格校验） | 2902477940 | 上古秘闻2.3 | <WORKSHOP>\2902477940\plugins\Next\MOD上古秘闻\SkillSeidJsonData\11.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0189 | P2 | 数据/JSON（严格校验） | 2902477940 | 上古秘闻2.3 | <WORKSHOP>\2902477940\plugins\Next\MOD上古秘闻\SkillSeidJsonData\140.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0190 | P2 | 数据/JSON（严格校验） | 2902477940 | 上古秘闻2.3 | <WORKSHOP>\2902477940\plugins\Next\MOD上古秘闻\SkillSeidJsonData\31.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0191 | P2 | 数据/JSON（严格校验） | 2902477940 | 上古秘闻2.3 | <WORKSHOP>\2902477940\plugins\Next\MOD上古秘闻\SkillSeidJsonData\39.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0192 | P2 | 数据/JSON（严格校验） | 2902477940 | 上古秘闻2.3 | <WORKSHOP>\2902477940\plugins\Next\MOD上古秘闻\SkillSeidJsonData\4.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0193 | P2 | 数据/JSON（严格校验） | 2902477940 | 上古秘闻2.3 | <WORKSHOP>\2902477940\plugins\Next\MOD上古秘闻\SkillSeidJsonData\56.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0194 | P2 | 数据/JSON（严格校验） | 2902477940 | 上古秘闻2.3 | <WORKSHOP>\2902477940\plugins\Next\MOD上古秘闻\SkillSeidJsonData\80.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0195 | P2 | 数据/JSON（严格校验） | 2922806508 | 门派俸禄平衡 | <WORKSHOP>\2922806508\plugins\Next\mod门派俸禄平衡\modConfig.json: JSON 解析失败: Invalid control character at | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0196 | P2 | 数据/JSON（严格校验） | 2931138439 | 四剑Mod | <WORKSHOP>\2931138439\plugins\Next\Mod_四剑\NData\FungusPatch\1四剑归一.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0197 | P2 | 数据/JSON（严格校验） | 2937251495 | 奇遇扩展-目标100个（目前*个） | <WORKSHOP>\2937251495\plugins\Next\mod-秘境数据\Data\StaticSkillSeidJsonData\1.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0198 | P2 | 数据/JSON（严格校验） | 2937251495 | 奇遇扩展-目标100个（目前*个） | <WORKSHOP>\2937251495\plugins\Next\mod-秘境秘境\NData\DialogEvent\秘境开启幻仙塔.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0199 | P2 | 数据/JSON（严格校验） | 2937251495 | 奇遇扩展-目标100个（目前*个） | <WORKSHOP>\2937251495\plugins\Next\mod-落霞仙子\NData\DialogEvent\奇遇扩展落霞残霞.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0200 | P2 | 数据/JSON（严格校验） | 2937251495 | 奇遇扩展-目标100个（目前*个） | <WORKSHOP>\2937251495\plugins\Next\mod-鬼市拍卖\NData\DialogEvent\奇遇扩展幽林鬼市.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0201 | P2 | 数据/JSON（严格校验） | 2942114468 | 道家控符术 | <WORKSHOP>\2942114468\plugins\Next\mod新项目\Data\AvatarJsonData.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0202 | P2 | 数据/JSON（严格校验） | 2942114468 | 道家控符术 | <WORKSHOP>\2942114468\plugins\Next\mod新项目\Data\NPCLeiXingDate.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0203 | P2 | 数据/JSON（严格校验） | 2942114468 | 道家控符术 | <WORKSHOP>\2942114468\plugins\Next\mod新项目\Data\NPCWuDaoJson.json: JSON 解析失败: Expecting ',' delimiter | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0204 | P2 | 数据/JSON（严格校验） | 2942114468 | 道家控符术 | <WORKSHOP>\2942114468\plugins\Next\mod新项目\Data\WuDaoJson.json: JSON 解析失败: Expecting ',' delimiter | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0205 | P2 | 数据/JSON（严格校验） | 2942114468 | 道家控符术 | <WORKSHOP>\2942114468\plugins\Next\mod新项目\NData\DialogEvent\中量道学理解.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0206 | P2 | 数据/JSON（严格校验） | 2942114468 | 道家控符术 | <WORKSHOP>\2942114468\plugins\Next\mod新项目\NData\DialogEvent\大量道学理解.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0207 | P2 | 数据/JSON（严格校验） | 2942114468 | 道家控符术 | <WORKSHOP>\2942114468\plugins\Next\mod新项目\NData\DialogEvent\少量道学理解.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0208 | P2 | 数据/JSON（严格校验） | 2942114468 | 道家控符术 | <WORKSHOP>\2942114468\plugins\Next\mod新项目\NData\DialogEvent\符咒制作.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0209 | P2 | 数据/JSON（严格校验） | 2943145909 | 更多可交互角色 | <WORKSHOP>\2943145909\plugins\Next\mod剑通碧落\Config\modConfig.json: JSON 解析失败: Invalid control character at | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0210 | P2 | 数据/JSON（严格校验） | 2943145909 | 更多可交互角色 | <WORKSHOP>\2943145909\plugins\Next\mod吞云\Config\modConfig.json: JSON 解析失败: Invalid control character at | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0211 | P2 | 数据/JSON（严格校验） | 2943145909 | 更多可交互角色 | <WORKSHOP>\2943145909\plugins\Next\mod钟焰\Config\modConfig.json: JSON 解析失败: Invalid control character at | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0212 | P2 | 数据/JSON（严格校验） | 2943145909 | 更多可交互角色 | <WORKSHOP>\2943145909\plugins\Next\mod阴冥海\Config\modConfig.json: JSON 解析失败: Invalid control character at | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0213 | P2 | 数据/JSON（严格校验） | 2943145909 | 更多可交互角色 | <WORKSHOP>\2943145909\plugins\Next\mod龙族\Config\modConfig.json: JSON 解析失败: Invalid control character at | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0214 | P2 | 数据/JSON（严格校验） | 2956964354 | 灵石兑换灵核和仙缘石 | <WORKSHOP>\2956964354\plugins\Next\mod灵石兑换灵核和仙缘石\Data\jiaoHuanShopGoods.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0215 | P2 | 数据/JSON（严格校验） | 2970719288 | 洞府增强 | <WORKSHOP>\2970719288\plugins\Next\mod洞府增强\modConfig.json: JSON 解析失败: Invalid control character at | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0216 | P2 | 数据/JSON（严格校验） | 2984821729 | 新增出生选择与特殊NPC剧情 | <WORKSHOP>\2984821729\plugins\Next\mod新出生\NData\DialogTrigger\银的交谈剧情触发器.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0217 | P2 | 数据/JSON（严格校验） | 2984821729 | 新增出生选择与特殊NPC剧情 | <WORKSHOP>\2984821729\plugins\Next\mod新出生\NData\DialogTrigger\银的时间变化剧情触发器.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0218 | P2 | 数据/JSON（严格校验） | 2984821729 | 新增出生选择与特殊NPC剧情 | <WORKSHOP>\2984821729\plugins\Next\mod新出生\NData\DialogTrigger\银的结束战斗触发器.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0219 | P2 | 数据/JSON（严格校验） | 2984821729 | 新增出生选择与特殊NPC剧情 | <WORKSHOP>\2984821729\plugins\Next\mod新出生\NData\DialogTrigger\银的进入场景剧情触发器.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0220 | P2 | 数据/JSON（严格校验） | 2986899319 | 舒适修仙2.0 | <WORKSHOP>\2986899319\plugins\Next\mod-舒适修仙-新增\Data\CreateAvatarJsonData.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0221 | P2 | 数据/JSON（严格校验） | 2986899319 | 舒适修仙2.0 | <WORKSHOP>\2986899319\plugins\Next\mod-舒适修仙-新增\Data\LianDanDanFangBiao.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0222 | P2 | 数据/JSON（严格校验） | 2986899319 | 舒适修仙2.0 | <WORKSHOP>\2986899319\plugins\Next\mod-舒适修仙-新增\NData\DialogEvent\使用化灵镜.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0223 | P2 | 数据/JSON（严格校验） | 3147572451 | 更好的灵石开局 | <WORKSHOP>\3147572451\plugins\Next\mod更好的灵石开局\CreateAvatarJsonData.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0224 | P2 | 数据/JSON（严格校验） | 3167298650 | 自用开局增强 | <WORKSHOP>\3167298650\plugins\Next\Mod自用开局增强\Data\CreateAvatarJsonData.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0225 | P2 | 数据/JSON（严格校验） | 3167298650 | 自用开局增强 | <WORKSHOP>\3167298650\plugins\Next\Mod自用开局增强\Data\BuffSeidJsonData\2.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0226 | P2 | 数据/JSON（严格校验） | 3167298650 | 自用开局增强 | <WORKSHOP>\3167298650\plugins\Next\Mod自用开局增强\Data\BuffSeidJsonData\5.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0227 | P2 | 数据/JSON（严格校验） | 3167298650 | 自用开局增强 | <WORKSHOP>\3167298650\plugins\Next\Mod自用开局增强\Data\BuffSeidJsonData\93.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0228 | P2 | 数据/JSON（严格校验） | 3167298650 | 自用开局增强 | <WORKSHOP>\3167298650\plugins\Next\Mod自用开局增强\Data\CrateAvatarSeidJsonData\1.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0229 | P2 | 数据/JSON（严格校验） | 3167298650 | 自用开局增强 | <WORKSHOP>\3167298650\plugins\Next\Mod自用开局增强\Data\CrateAvatarSeidJsonData\12.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0230 | P2 | 数据/JSON（严格校验） | 3167298650 | 自用开局增强 | <WORKSHOP>\3167298650\plugins\Next\Mod自用开局增强\Data\CrateAvatarSeidJsonData\13.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0231 | P2 | 数据/JSON（严格校验） | 3167298650 | 自用开局增强 | <WORKSHOP>\3167298650\plugins\Next\Mod自用开局增强\Data\CrateAvatarSeidJsonData\15.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0232 | P2 | 数据/JSON（严格校验） | 3167298650 | 自用开局增强 | <WORKSHOP>\3167298650\plugins\Next\Mod自用开局增强\Data\CrateAvatarSeidJsonData\16.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0233 | P2 | 数据/JSON（严格校验） | 3167298650 | 自用开局增强 | <WORKSHOP>\3167298650\plugins\Next\Mod自用开局增强\Data\CrateAvatarSeidJsonData\2.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0234 | P2 | 数据/JSON（严格校验） | 3167298650 | 自用开局增强 | <WORKSHOP>\3167298650\plugins\Next\Mod自用开局增强\Data\CrateAvatarSeidJsonData\22.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0235 | P2 | 数据/JSON（严格校验） | 3167298650 | 自用开局增强 | <WORKSHOP>\3167298650\plugins\Next\Mod自用开局增强\Data\CrateAvatarSeidJsonData\5.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0236 | P2 | 数据/JSON（严格校验） | 3167298650 | 自用开局增强 | <WORKSHOP>\3167298650\plugins\Next\Mod自用开局增强\Data\CrateAvatarSeidJsonData\6.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0237 | P2 | 数据/JSON（严格校验） | 3167298650 | 自用开局增强 | <WORKSHOP>\3167298650\plugins\Next\Mod自用开局增强\Data\CrateAvatarSeidJsonData\7.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0238 | P2 | 数据/JSON（严格校验） | 3167298650 | 自用开局增强 | <WORKSHOP>\3167298650\plugins\Next\Mod自用开局增强\Data\CrateAvatarSeidJsonData\8.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0239 | P2 | 数据/JSON（严格校验） | 3310238506 | 不同境界每回合吸收灵气数量调整mod | <WORKSHOP>\3310238506\plugins\Next\mod不同境界初始灵气调整\Config\modConfig.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0240 | P2 | 数据/JSON（严格校验） | 3330658127 | 自由世界拓展--龙族mod V.0.91 | <WORKSHOP>\3330658127\plugins\Next\mod新项目\NData\FungusPatch\渡劫和其他.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0241 | P2 | 数据/JSON（严格校验） | 3373688330 | 炼器灵纹修改2.0！ | <WORKSHOP>\3373688330\plugins\Next\Mod灵纹强化\LianQiLingWenBiao.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0242 | P2 | 数据/JSON（严格校验） | 3447098927 | 功能又多又强大的万象之心 | <WORKSHOP>\3447098927\plugins\Next\mod万象之心\NData\DialogEvent\万象之心-挑战空间.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0243 | P2 | 数据/JSON（严格校验） | 3447098927 | 功能又多又强大的万象之心 | <WORKSHOP>\3447098927\plugins\Next\mod万象之心\NData\DialogTrigger\触发器-万象之心-使用.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0244 | P2 | 数据/JSON（严格校验） | 3448582315 | modNPC助力培养突破 | <WORKSHOP>\3448582315\plugins\Next\modNPC助力培养突破\DialogEvent\崆峒印.json: JSON 解析失败: Expecting value | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0245 | P2 | 数据/JSON（严格校验） | 3448605471 | 固定回收商人 | <WORKSHOP>\3448605471\plugins\Next\mod回收商人\Data\BackpackJsonData.json: JSON 解析失败: Expecting ',' delimiter | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0246 | P2 | 数据/JSON（严格校验） | 3448769665 | 刷怪战斗组合包 | <WORKSHOP>\3448769665\plugins\Next\mod刷怪战斗类\DropInfoJsonData.json: JSON 解析失败: Expecting property name enclosed in double quotes | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0247 | P2 | 数据/JSON（严格校验） | 3448769665 | 刷怪战斗组合包 | <WORKSHOP>\3448769665\plugins\Next\mod刷怪战斗类\Modconfig.json: JSON 解析失败: Invalid control character at | 先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。 | pending |
| T-0248 | P3 | 版本/环境 | 全局/待定位 | 待定位 | Steam appmanifest buildid=14198577，StateFlags=4，lastupdated=。 | 记录 Steam 客户端实际游戏版本；版本号相同仍需结合更新日期判断。 | pending |

## 全量 Mod 覆盖表

| 工坊 ID | 名称 | 形式 | 状态 | 关联任务 |
|---------|------|------|------|----------|
| 2824332242 | 宵夜前置库 1.0 | DLL+Mod.bin | unverified | 0 |
| 2824340886 | 自定义立绘 1.4.0 | DLL+Mod.bin | unverified | 0 |
| 2824349934 | 基础框架-BepInEx（必须安装） | DLL+Mod.bin | unverified | 0 |
| 2824422551 | NPC快速交互 | DLL+Mod.bin | unverified | 0 |
| 2824422899 | 更改称号 | DLL+Mod.bin | unverified | 0 |
| 2824423276 | 更好的表白 | DLL+Mod.bin | unverified | 0 |
| 2824423511 | 模拟炼丹 | DLL+Mod.bin | unverified | 0 |
| 2824424803 | 更好的论道 | DLL+Mod.bin | unverified | 0 |
| 2824845357 | Next - Mod前置框架 0.9.1 | DLL+Mod.bin | affected | 1 |
| 2825114586 | 宵夜修改器 1.5.2 | DLL+Mod.bin | unverified | 0 |
| 2825146601 | 更多更强的出生选择 | DLL+Next+Mod.bin | unverified | 0 |
| 2825149833 | 更好的灵根 | DLL+Next+Mod.bin | unverified | 0 |
| 2825156070 | 东石谷黑商 | Next+Mod.bin | unverified | 0 |
| 2825157051 | 东石谷黑商附属-财富之石 | DLL+Next+Mod.bin | unverified | 0 |
| 2825157272 | 黑市商人附属-炼丹石 | DLL+Next+Mod.bin | unverified | 0 |
| 2825160925 | 技能整理 | DLL+Mod.bin | unverified | 0 |
| 2825162198 | 简单收获 | DLL+Mod.bin | unverified | 0 |
| 2825162391 | 地图增强 | DLL+Mod.bin | unverified | 0 |
| 2825162944 | 更多存档 | DLL+Mod.bin | unverified | 0 |
| 2825167669 | 批量使用 | DLL+Mod.bin | unverified | 0 |
| 2825171993 | 青灵法袍增强 | Next+Mod.bin | unverified | 0 |
| 2825172907 | 五府锻元诀增强 | Next+Mod.bin | unverified | 0 |
| 2825183299 | 【鼠标MOD】觅长生WIKI同款鼠标 | DLL+Mod.bin | unverified | 0 |
| 2825184681 | 无限神秘绿瓶 | DLL+Mod.bin | unverified | 0 |
| 2825188700 | 商店增强mod | Mod.bin | unverified | 0 |
| 2825202474 | 【插件配置】BepInEx插件管理器 | DLL+Mod.bin | unverified | 0 |
| 2825257451 | 异火传说【老】（燚帝传承） | Next+Mod.bin | unverified | 0 |
| 2825299627 | 更多更强的奇遇 | Next+Mod.bin | unverified | 0 |
| 2825326371 | Arkania的交易助手(掏包福音) | DLL+Mod.bin | unverified | 0 |
| 2825377523 | Arkania的便捷MOD(原拓展杂项) | DLL+Mod.bin | unverified | 0 |
| 2825387430 | Arkania的远距拍卖会 | DLL+Mod.bin | unverified | 0 |
| 2825503994 | 370点悟道点上限，更高效的论道 | Next+Mod.bin | affected | 3 |
| 2825516274 | 显示npc修为进度 | DLL+Mod.bin | affected | 1 |
| 2825527330 | 论道提升关系和属性 | DLL+Next+Mod.bin | affected | 3 |
| 2825533745 | 丹药耐药翻倍，寿命丹药大幅增强 | Next+Mod.bin | unverified | 0 |
| 2825570335 | 神凰不灭体 | Next+Mod.bin | unverified | 0 |
| 2825570546 | 开局抽到锦鲤福袋 | Next+Mod.bin | unverified | 0 |
| 2825583012 | 【物品】一键提升NPC突破成功率 | Next+Mod.bin | unverified | 0 |
| 2825624960 | 遁术.金乌化虹之术 | Next+Mod.bin | unverified | 0 |
| 2825627625 | 功法.一气化三清 | Next+Mod.bin | unverified | 0 |
| 2825644141 | 《御仙诀》 | Next+Mod.bin | affected | 1 |
| 2825689897 | ※ 地元仙寿丹 寿元+500 | Mod.bin | unverified | 0 |
| 2825690408 | ※ 三倍洞府灵气 | Mod.bin | unverified | 0 |
| 2825691306 | ※ 宁州山洞优化 极大概率 裂气斩 | Mod.bin | unverified | 0 |
| 2825692053 | ※岛屿优化,高概率2药草元婴,删除垃圾 | Mod.bin | unverified | 0 |
| 2825694924 | ※提高岛屿妖兽,商人出现概率 | Mod.bin | unverified | 0 |
| 2825696997 | ※ 拍卖行优化 六品权重增加 拍品增加 | Mod.bin | unverified | 0 |
| 2825698752 | ※ 异界天魔 天赋 | Mod.bin | affected | 5 |
| 2825699329 | ※ 陨龙之地30年刷新 | Mod.bin | unverified | 0 |
| 2825699815 | ※中草阁&问道楼 增加实用商品&突破神通 | Mod.bin | unverified | 0 |
| 2825715474 | 聚变换灵经 | Next+Mod.bin | unverified | 0 |
| 2825730234 | npc统一性别生成 | DLL+Next+Mod.bin | unverified | 0 |
| 2825748102 | 《五府煅元诀》_改 | Mod.bin | affected | 1 |
| 2825753874 | 《九转游身剑》_改 | Mod.bin | affected | 1 |
| 2826238606 | 人皇经二件套 | Next+Mod.bin | unverified | 0 |
| 2826337319 | 控火优化+丹圣十倍产药 | DLL+Mod.bin | unverified | 0 |
| 2826338297 | 无耐药性 | DLL+Mod.bin | unverified | 0 |
| 2826445803 | 古风立绘 | Mod.bin | unverified | 0 |
| 2826740720 | 背包物品数量显示(3DM搬运) | DLL+Mod.bin | unverified | 0 |
| 2826745924 | 更近的告示(3DM搬运) | DLL+Mod.bin | unverified | 0 |
| 2826849208 | 加强雾系功法 | Next+Mod.bin | affected | 5 |
| 2826894728 | 【月之公主】菈妮（剧情拓展） | Next+Mod.bin | unverified | 0 |
| 2827001750 | 【小萌】灵田优化一键收割 0.1.1 | DLL+Mod.bin | unverified | 0 |
| 2828756869 | 炼器修改增强 | Next+Mod.bin | unverified | 0 |
| 2828773706 | 种田大法，所有的药材均可种植（包括妖丹） | Next+Mod.bin | unverified | 0 |
| 2828847727 | 【风铃】灵田增强 | DLL+Mod.bin | unverified | 0 |
| 2829150701 | 灵核兑换仙缘石 | Mod.bin | unverified | 0 |
| 2830200537 | 阵法修改 | Next+Mod.bin | affected | 1 |
| 2830211617 | 更多实用工具（奶油的前置库） | DLL+Mod.bin | affected | 1 |
| 2830212413 | 更多实用功能 | DLL+Mod.bin | unverified | 0 |
| 2830216834 | 灵舟移速修改 | Mod.bin | affected | 1 |
| 2830356783 | 功法神通学习拓展 | DLL+Mod.bin | unverified | 0 |
| 2830415674 | 月寧的魔道扩展 | DLL+Next+Mod.bin | affected | 2 |
| 2830417541 | 月寧的五行剑扩展 | Next+Mod.bin | unverified | 0 |
| 2832187338 | 垃圾MOD 丹道采集 | Mod.bin | unverified | 0 |
| 2833134197 | 取消创建人物时开局天赋间的冲突限制 | DLL+Mod.bin | unverified | 0 |
| 2833372269 | 《九转游身剑》·改（急速叠剑气） | Next+Mod.bin | unverified | 0 |
| 2834492333 | 修改NPC喜好 | Next+Mod.bin | unverified | 0 |
| 2834563142 | 立绘合集.2022.7.13 | Mod.bin | unverified | 0 |
| 2836962329 | 腐蚀变为debuff | Next+Mod.bin | unverified | 0 |
| 2837482437 | 100%截杀掉落（物品+灵石） | Mod.bin | affected | 1 |
| 2837483610 | 十倍双修效率 | Mod.bin | unverified | 0 |
| 2838215105 | 觅长生世界拓展 | DLL+Next+Mod.bin | affected | 3 |
| 2839115884 | “识药”“鉴草”采药效率提升10倍 | Next+Mod.bin | unverified | 0 |
| 2841242399 | 采购商 | DLL+Mod.bin | unverified | 0 |
| 2844195015 | 海域情报大促销 | Next+Mod.bin | unverified | 0 |
| 2844206862 | 魔道妖女扩展 | DLL+Next+Mod.bin | affected | 2 |
| 2844498832 | 门派俸禄根据声望提升 | Next+Mod.bin | unverified | 0 |
| 2845024450 | 更改成丹数量（可随机） | DLL+Mod.bin | unverified | 0 |
| 2845885955 | 商店资金增加 | Mod.bin | unverified | 0 |
| 2847266322 | NPC初见消除不满 | DLL+Mod.bin | unverified | 0 |
| 2847624953 | 通明剑心 | Next+Mod.bin | unverified | 0 |
| 2848111352 | 宗门固定丹药法宝收购商人 | DLL+Next+Mod.bin | affected | 1 |
| 2848835654 | 开局战败（涩涩警告） | Next+Mod.bin | unverified | 0 |
| 2851029291 | 林府王登战败剧情（含涩涩）（仅女主才有） | Next+Mod.bin | unverified | 0 |
| 2851548280 | 更多开局天赋 | Next+Mod.bin | unverified | 0 |
| 2853368343 | 英杰会无境界限制 | Next+Mod.bin | unverified | 0 |
| 2853989197 | 韩天尊的法宝和功法 | Next+Mod.bin | unverified | 0 |
| 2854135946 | 【涩涩】少女?(26)努力在宁洲赚零花钱 | Next+Mod.bin | affected | 35 |
| 2854700477 | 星辰泪修改机制：无需装备，在背包直接生效 | Next+Mod.bin | unverified | 0 |
| 2855472534 | 灵根额外回灵效果 | Next+Mod.bin | unverified | 0 |
| 2857164858 | 快速跳过简单战斗 | DLL+Mod.bin | affected | 1 |
| 2858015244 | 背包优化 | DLL+Mod.bin | affected | 1 |
| 2861998223 | 禾山道MOD | Next+Mod.bin | unverified | 0 |
| 2862782448 | 觅长生内置修改器 2.3 | DLL+Mod.bin | affected | 1 |
| 2863976742 | 允许150年元婴的玩家触发李青麟的任务 | Next+Mod.bin | unverified | 0 |
| 2864293968 | 雾系强化 | Next+Mod.bin | unverified | 0 |
| 2867377621 | 裁布大法好（瑟瑟）+私人管家（可安排采药 | Next+Mod.bin | affected | 1 |
| 2869123342 | 星河特许令牌 | Next+Mod.bin | unverified | 0 |
| 2870376189 | 新增门派【黑煞教】 | Next+Mod.bin | unverified | 0 |
| 2871415782 | 全新冰派Mod | Next+Mod.bin | unverified | 0 |
| 2873047094 | 【剧情】林沐心大婚mod | Next+Mod.bin | unverified | 0 |
| 2873946170 | 更合理的龙族功法 | Mod.bin | unverified | 0 |
| 2876319463 | 魔气修改 | Next+Mod.bin | unverified | 0 |
| 2877486299 | 【剧情】林沐雪剧情补全计划Mod | Next+Mod.bin | unverified | 0 |
| 2877828137 | 阴魂珠(赚零钱的拓展mod) | Next+Mod.bin | unverified | 0 |
| 2878242771 | 新增门派【千竹教】 | Next+Mod.bin | unverified | 0 |
| 2879789256 | 仙界藥典 | Next+Mod.bin | unverified | 0 |
| 2880489005 | 月寧的宗门商店扩展 | Next+Mod.bin | unverified | 0 |
| 2882341033 | 神州折剑录 | Next+Mod.bin | unverified | 0 |
| 2883389486 | 炼丹助手 | DLL+Mod.bin | unverified | 0 |
| 2883731631 | 玄武剑阵_加强版 | Next+Mod.bin | unverified | 0 |
| 2883758996 | 三才剑阵_加强版 | Next+Mod.bin | unverified | 0 |
| 2883809994 | 装备更多辅修功法 | DLL+Mod.bin | affected | 1 |
| 2884814679 | 更有趣的出生特性-神识流 | Next+Mod.bin | unverified | 0 |
| 2885060630 | 玄冰凝骨术_加强版 | Mod.bin | unverified | 0 |
| 2885071100 | 间接装备更多功法 | DLL+Next+Mod.bin | affected | 1 |
| 2885094916 | 更有趣的出生特性-冰霜流 | Next+Mod.bin | unverified | 0 |
| 2885639581 | 奶油龙族血脉天赋补丁 | DLL+Mod.bin | unverified | 0 |
| 2886452861 | F10一键寻人 | DLL+Mod.bin | affected | 1 |
| 2888826639 | 全门派药房终极强化，全门派丹圣 | DLL+Mod.bin | unverified | 0 |
| 2889625867 | 【剧情】御剑门清荷 | DLL+Next+Mod.bin | unverified | 0 |
| 2891841778 | 瑟瑟！ | Mod.bin | unverified | 0 |
| 2891857119 | 无丹毒Mod | DLL+Next+Mod.bin | unverified | 0 |
| 2892537263 | 月寧的剧情前置扩展 | DLL+Next+Mod.bin | unverified | 0 |
| 2892756912 | 更好的论道Plus | DLL+Mod.bin | unverified | 0 |
| 2893154321 | 月寧的天魔道主扩展 | DLL+Next+Mod.bin | unverified | 0 |
| 2893246439 | 预计日期 | DLL+Mod.bin | unverified | 0 |
| 2894627434 | 更好的休息 | DLL+Mod.bin | unverified | 0 |
| 2895865126 | 五色华光 | Next+Mod.bin | affected | 1 |
| 2896738522 | 《幻影玄灵决》 | Next+Mod.bin | unverified | 0 |
| 2897205567 | 《神龙翱翔录》 | Next+Mod.bin | unverified | 0 |
| 2897391363 | 自定义副本 | DLL+Mod.bin | unverified | 0 |
| 2897451176 | 更好的传送 | DLL+Mod.bin | unverified | 0 |
| 2898557462 | 更好的瑟瑟 | DLL+Mod.bin | unverified | 0 |
| 2898663653 | 更多宗门俸禄 | Next+Mod.bin | unverified | 0 |
| 2898671124 | 【开局Mod】开局天赋点无限（转） | DLL+Mod.bin | unverified | 0 |
| 2900309538 | 异火扩展，MORE,MOREMORE | Next+Mod.bin | unverified | 0 |
| 2900375558 | 《青元剑诀》功法 | Next+Mod.bin | unverified | 0 |
| 2900925675 | 炼器强化-自定义灵力倍率 | DLL+Mod.bin | unverified | 0 |
| 2900933653 | 真正的诛仙剑 | Next+Mod.bin | unverified | 0 |
| 2901788664 | 真正的随机 | DLL+Mod.bin | unverified | 0 |
| 2902102767 | 新手菜鸟专用 | Next+Mod.bin | unverified | 0 |
| 2902348517 | NPC属性修改器（支持保送、修改喜好） | DLL+Mod.bin | unverified | 0 |
| 2902477940 | 上古秘闻2.3 | Next+Mod.bin | affected | 9 |
| 2902750904 | 金丹获赠白帝令+有门派也可加入白帝楼内阁 | Next+Mod.bin | unverified | 0 |
| 2903789205 | 多倍采集-自定义倍率（支持灵核） | DLL+Mod.bin | unverified | 0 |
| 2904506798 | 111 | Next+Mod.bin | unverified | 0 |
| 2906651142 | 自定义双修动画增强版18X（原作者宵夜） | DLL+Mod.bin | affected | 1 |
| 2911330553 | 雾系小加强 | Next+Mod.bin | unverified | 0 |
| 2913546533 | 论道加强 | Mod.bin | unverified | 0 |
| 2915313797 | 《炙炎三才阵》_改 | Mod.bin | unverified | 0 |
| 2916366424 | 右键施法 | DLL+Mod.bin | unverified | 0 |
| 2916428677 | 随身爷爷立绘替换 | Next+Mod.bin | unverified | 0 |
| 2916732652 | 更好的任务 | Next+Mod.bin | unverified | 0 |
| 2918361127 | 人物特效mod | Next+Mod.bin | unverified | 0 |
| 2918453619 | 随身爷爷替换 | Next+Mod.bin | unverified | 0 |
| 2918900380 | 触发仙剑mod | Next+Mod.bin | unverified | 0 |
| 2918981862 | 解除天赋锁定 | Mod.bin | unverified | 0 |
| 2920812604 | 刺杀NPC不掉声望 | DLL+Mod.bin | affected | 1 |
| 2920911522 | 荒天帝传承——功法《他化自在大法》 | Next+Mod.bin | affected | 1 |
| 2921046709 | NextMoreCommand | DLL+Next+Mod.bin | affected | 2 |
| 2921161434 | 更多奇遇与任务 | Next+Mod.bin | unverified | 0 |
| 2921819792 | 悟道按照境界限制 | DLL+Mod.bin | unverified | 0 |
| 2922079838 | 药堂学徒解锁全部草药药性 | Mod.bin | unverified | 0 |
| 2922433207 | 【剧情】坏女人星凝 | DLL+Next+Mod.bin | unverified | 0 |
| 2922491180 | 更多的灵核兑换 | Next+Mod.bin | unverified | 0 |
| 2922806508 | 门派俸禄平衡 | Next+Mod.bin | affected | 2 |
| 2922938036 | 斗破大陆 | DLL+Next+Mod.bin | unverified | 0 |
| 2923123935 | ScriptEngine(热更新) | DLL+Mod.bin | unverified | 0 |
| 2923578825 | 逸风城宝器轩小小姐的法宝多样性计划 | Next+Mod.bin | unverified | 0 |
| 2924443736 | zoran自用立绘 | Mod.bin | unverified | 0 |
| 2924445463 | 更好的小绿瓶 | Next+Mod.bin | unverified | 0 |
| 2924668696 | 风雨楼传承开局 | Next+Mod.bin | unverified | 0 |
| 2924698272 | 炼丹功能拓展 | DLL+Mod.bin | unverified | 0 |
| 2924821574 | 【身临其境换装系统】-主体 | Next+Mod.bin | affected | 1 |
| 2924837840 | 自动发放门派俸禄mod | DLL+Mod.bin | unverified | 0 |
| 2924894116 | 更炸裂的双修 | DLL+Mod.bin | affected | 1 |
| 2925495407 | 打野怪获得声望 | DLL+Mod.bin | affected | 1 |
| 2925867304 | 天机大比赛前对话优化 | DLL+Mod.bin | unverified | 0 |
| 2926384750 | 悟道丹增强 | Next+Mod.bin | unverified | 0 |
| 2926428137 | 功法突破时间改为1月（转自3DM） | Next+Mod.bin | unverified | 0 |
| 2926963480 | 天机阁调查时间缩短 | Next+Mod.bin | unverified | 0 |
| 2927151128 | 风雨楼传送令牌Mod | Next+Mod.bin | unverified | 0 |
| 2927152021 | 魅魔转世 | Next+Mod.bin | unverified | 0 |
| 2927207638 | 取消魔气不能作为同系灵气使用的限制 | DLL+Mod.bin | unverified | 0 |
| 2928160394 | 【身临其境换装扩展】-绅士动画 | Next+Mod.bin | unverified | 0 |
| 2928220436 | （200-212）MOD立绘_内衣秀 | Mod.bin | unverified | 0 |
| 2929474347 | 更多NPC信息 | DLL+Mod.bin | unverified | 0 |
| 2929475869 | 便捷功能整合（NPC耐药、主城告示等） | DLL+Mod.bin | unverified | 0 |
| 2930134144 | 天赋解锁 | DLL+Mod.bin | unverified | 0 |
| 2930743781 | 多处显示NPC修为百分比 | DLL+Mod.bin | unverified | 0 |
| 2930832210 | 炼丹炉耐久刚好用完能正常出丹 | DLL+Mod.bin | unverified | 0 |
| 2930889518 | 交易助手增强(可筛丹炉、技能、功法) | DLL+Mod.bin | unverified | 0 |
| 2931138439 | 四剑Mod | Next+Mod.bin | affected | 1 |
| 2931301857 | 风雨楼悬赏强化 | DLL+Mod.bin | unverified | 0 |
| 2931846573 | 【小游戏】东石谷赌玉小摊 | Next+Mod.bin | unverified | 0 |
| 2932186022 | 五行混沌体 | Next+Mod.bin | unverified | 0 |
| 2932251745 | 不吃宵夜AI绘画立绘 | Mod.bin | unverified | 0 |
| 2932264811 | 器灵姐姐给你当师父你喜欢么（可自定义） | Next+Mod.bin | unverified | 0 |
| 2932392755 | 可以同时追踪多个任务 | DLL+Mod.bin | unverified | 0 |
| 2932536847 | 觅长生×不双修就去世 联动DLC | Mod.bin | unverified | 0 |
| 2932612943 | Arkania的拍卖会刷新器Steam | DLL+Mod.bin | unverified | 0 |
| 2932993373 | 装备显示属性ID | DLL+Mod.bin | unverified | 0 |
| 2933351829 | 宁州骚话合集 | Next+Mod.bin | unverified | 0 |
| 2934180563 | NPC跟随mod | Next+Mod.bin | affected | 1 |
| 2934285531 | 丹炉增强Mod | DLL+Mod.bin | unverified | 0 |
| 2935247227 | 传音符联系人优化 | DLL+Mod.bin | unverified | 0 |
| 2936679855 | 便捷跳过当前回合 | DLL+Next+Mod.bin | unverified | 0 |
| 2937247049 | 【涩涩】合欢宗 | Next+Mod.bin | unverified | 0 |
| 2937251495 | 奇遇扩展-目标100个（目前*个） | DLL+Next+Mod.bin | affected | 5 |
| 2937486790 | 港澳东石谷-高利贷 | DLL+Mod.bin | unverified | 0 |
| 2937572587 | 山洞传承 | Mod.bin | unverified | 0 |
| 2938056357 | 丹炉无限容量 | DLL+Mod.bin | unverified | 0 |
| 2938512913 | 自定义立绘（1400+，含色色 | Mod.bin | unverified | 0 |
| 2939849884 | 炼丹丹方丹药草药显示药性药力 | DLL+Mod.bin | unverified | 0 |
| 2939886216 | 联机摆摊论道Chating Online | DLL+Mod.bin | affected | 3 |
| 2939898116 | 太虚剑神 | DLL+Next+Mod.bin | unverified | 0 |
| 2939918022 | 雨萱的小店 | DLL+Next+Mod.bin | unverified | 0 |
| 2940317877 | 学习功法直接第五层 | DLL+Mod.bin | unverified | 0 |
| 2940678712 | 【金丹NPC自动获得道号】 | DLL+Mod.bin | unverified | 0 |
| 2942114468 | 道家控符术 | Next+Mod.bin | affected | 9 |
| 2942286878 | 修仙人口动态调整 | DLL+Mod.bin | unverified | 0 |
| 2943009366 | 暂停时间 | DLL+Mod.bin | unverified | 0 |
| 2943145909 | 更多可交互角色 | Next+Mod.bin | affected | 10 |
| 2943954733 | 港澳东石谷-宁州足疗 | DLL+Mod.bin | unverified | 0 |
| 2944843137 | 可调战斗截杀掉落率 | DLL+Mod.bin | unverified | 0 |
| 2946826370 | 微风的工具库 | DLL+Mod.bin | affected | 1 |
| 2946912994 | 【剧情】妖界 | DLL+Next+Mod.bin | unverified | 0 |
| 2950025898 | 异灵气框架 | DLL+Mod.bin | unverified | 0 |
| 2950886963 | 战斗情绪系统 | Next+Mod.bin | affected | 1 |
| 2951535735 | JTools | DLL+Next+Mod.bin | unverified | 0 |
| 2951680643 | 再见星玲去除境界限制 | Next+Mod.bin | unverified | 0 |
| 2953889950 | 紫菱剧情【百花圣体·五毒之体·五行毒修】 | Next+Mod.bin | unverified | 0 |
| 2954789181 | 一键加特殊微信_微移除好友功能_额外洞府 | DLL+Mod.bin | unverified | 0 |
| 2956964354 | 灵石兑换灵核和仙缘石 | Next+Mod.bin | affected | 1 |
| 2957854921 | 自动检查ModId冲突 | DLL+Next+Mod.bin | unverified | 0 |
| 2959027287 | 五行冰剑流 | Next+Mod.bin | affected | 1 |
| 2959861130 | 月寧的全流派增强扩展 | DLL+Next+Mod.bin | affected | 2 |
| 2959903052 | 自动检测订阅前置Mod | DLL+Next+Mod.bin | affected | 1 |
| 2961686991 | 游戏内置更新公告 | DLL+Mod.bin | unverified | 0 |
| 2963186189 | 【攸宁】鲲鹏秘传 | DLL+Next+Mod.bin | unverified | 0 |
| 2964043490 | 灵气入槽强化 | DLL+Mod.bin | unverified | 0 |
| 2965278286 | [R18涩涩][略重口]“虫母”mod | Next+Mod.bin | unverified | 0 |
| 2965286897 | [R18涩涩][略重口]玩家立绘差分 | Mod.bin | unverified | 0 |
| 2968233692 | 【灵界】v4.1.8 | DLL+Next+Mod.bin | affected | 2 |
| 2968938811 | 吞天魔功 | DLL+Mod.bin | unverified | 0 |
| 2969320174 | 玄伶剧情【洛水女神·水剑强化·傲娇脑婆】 | Next+Mod.bin | unverified | 0 |
| 2970310725 | 自动弃牌扩展 | DLL+Next+Mod.bin | unverified | 0 |
| 2970719288 | 洞府增强 | Next+Mod.bin | affected | 2 |
| 2974045833 | 剑修但神识流 | Next+Mod.bin | affected | 1 |
| 2975033056 | NPC教导框架 | DLL+Next+Mod.bin | affected | 1 |
| 2984821729 | 新增出生选择与特殊NPC剧情 | Next+Mod.bin | affected | 4 |
| 2986899319 | 舒适修仙2.0 | Next+Mod.bin | affected | 3 |
| 2989247433 | 自由世界拓展系列----前置功法库 | Next+Mod.bin | unverified | 0 |
| 2989270221 | 洪荒工具库 | DLL+Next+Mod.bin | affected | 2 |
| 2996942444 | 更好的水疗 | Next+Mod.bin | unverified | 0 |
| 2997702639 | 道术法宝——五行灭仙剑 | Next+Mod.bin | unverified | 0 |
| 2998696446 | 鸿蒙突破法 | Next+Mod.bin | unverified | 0 |
| 2999480574 | 契合原版画风的立绘合集（瑟瑟版） | Mod.bin | unverified | 0 |
| 3008018063 | NPC复活系统 | DLL+Mod.bin | unverified | 0 |
| 3009596144 | 动画立绘111111111111111 | Mod.bin | unverified | 0 |
| 3014667529 | 【雌小鬼青梅的她与木讷竹马的你】灼烧引力 | Next+Mod.bin | unverified | 0 |
| 3015107039 | 宗门大比第10年可参加（除星河） | Next+Mod.bin | unverified | 0 |
| 3018079482 | 驱阵显示具体效果 | Next+Mod.bin | unverified | 0 |
| 3018994631 | 埋久工具库 | DLL+Next+Mod.bin | affected | 2 |
| 3022469099 | 【攸宁】收徒系统&夺舍重修 | DLL+Next+Mod.bin | affected | 5 |
| 3033711351 | 自定义动态立绘 | DLL+Mod.bin | affected | 5 |
| 3036375756 | 觅长生自定义地图 | DLL+Mod.bin | unverified | 0 |
| 3036375995 | 自定义地图Demo | Next+Mod.bin | unverified | 0 |
| 3036398280 | 自定义地图编辑器 | Mod.bin | unverified | 0 |
| 3036958517 | Next自定义GUI范例 | Mod.bin | unverified | 0 |
| 3039347986 | 更强的悟性 | DLL+Mod.bin | unverified | 0 |
| 3039830502 | 更多场景过渡动画 | DLL+Mod.bin | unverified | 0 |
| 3053735691 | 扩展林沐心日常剧情 | Next+Mod.bin | unverified | 0 |
| 3059028675 | 不双修就去世大型DLC联动之双修mod | DLL+Mod.bin | affected | 1 |
| 3069370857 | 获得所有药材 | Next+Mod.bin | unverified | 0 |
| 3090843027 | 羲和的异世来客【测试版2.0】 | DLL+Next+Mod.bin | affected | 1 |
| 3091540214 | Pet-灵兽框架v0.1.7 | DLL+Next+Mod.bin | affected | 4 |
| 3091785838 | 【攸宁】宝可梦数据库 | Next+Mod.bin | unverified | 0 |
| 3124698306 | 【攸宁】工具库全指令整理 | Next+Mod.bin | unverified | 0 |
| 3129797734 | 小绿瓶吸收天地灵气 | DLL+Mod.bin | unverified | 0 |
| 3136918077 | 开局天赋 | Next+Mod.bin | unverified | 0 |
| 3147572451 | 更好的灵石开局 | Mod.bin | affected | 1 |
| 3151895616 | 古风/AI/SS 立绘 | Mod.bin | unverified | 0 |
| 3152804483 | 鸢本【化尘尘沙阵·强化】 | DLL+Next+Mod.bin | unverified | 0 |
| 3153097460 | 炼器修改 | Next+Mod.bin | unverified | 0 |
| 3158338451 | 血煞七劫功 | Next+Mod.bin | unverified | 0 |
| 3167298650 | 自用开局增强 | Next+Mod.bin | affected | 15 |
| 3168757634 | 自由世界拓展系列--冥府途径 | Next+Mod.bin | affected | 3 |
| 3170349168 | 灵药堂驻门派丹药回收商 | DLL+Next+Mod.bin | affected | 1 |
| 3174406319 | 快速探查 | DLL+Next+Mod.bin | unverified | 0 |
| 3177806664 | 逆生三重（剧情已更新） | Next+Mod.bin | unverified | 0 |
| 3195568355 | 采药效率提高 | Next+Mod.bin | unverified | 0 |
| 3195573468 | 门派俸禄提高 | Next+Mod.bin | unverified | 0 |
| 3195762545 | 采集灵核效率提高 | Next+Mod.bin | unverified | 0 |
| 3208743147 | 自由世界拓展系列--雷劫化身 | Next+Mod.bin | affected | 1 |
| 3212803958 | 白帝楼批量兑换 | DLL+Mod.bin | unverified | 0 |
| 3212843226 | 透视 | DLL+Mod.bin | unverified | 0 |
| 3212934781 | 天机阁调查情报默认最短时间 | DLL+Mod.bin | unverified | 0 |
| 3213761634 | 宁州港口更多NPC | DLL+Mod.bin | unverified | 0 |
| 3215167955 | 简单论道 | DLL+Mod.bin | unverified | 0 |
| 3216700766 | 大航海术 | DLL+Mod.bin | unverified | 0 |
| 3217535823 | 3000NPC拟真 | Next+Mod.bin | unverified | 0 |
| 3220043185 | 丹圣倪旭欣 | Next+Mod.bin | unverified | 0 |
| 3229414369 | 自由世界拓展系列----自由流程 | Next+Mod.bin | unverified | 0 |
| 3236926115 | 五行剑法灵气入槽优化 | DLL+Mod.bin | unverified | 0 |
| 3240803729 | 真实伤害补丁 | DLL+Next+Mod.bin | unverified | 0 |
| 3244180769 | 一剑钟情 | Next+Mod.bin | unverified | 0 |
| 3246906071 | 神交法-加强双修效果 | Next+Mod.bin | unverified | 0 |
| 3250718851 | 自然练化精元 | DLL+Mod.bin | unverified | 0 |
| 3253377410 | 瑟瑟大欧派立绘组合包 | Mod.bin | unverified | 0 |
| 3256772011 | 杀戮之道 | DLL+Next+Mod.bin | unverified | 0 |
| 3262983941 | 【合理优化】超高质量的立绘包 2024 | Mod.bin | unverified | 0 |
| 3263694188 | 【合理优化】超高质量的双修增强【已失效】 | Mod.bin | unverified | 0 |
| 3264542161 | 龙族钓鱼佬 | DLL+Next+Mod.bin | unverified | 0 |
| 3264804673 | 《冥寒纳雾功》 | Next+Mod.bin | unverified | 0 |
| 3267540211 | 传音符自动领取（天机阁除外）、删除联系人 | DLL+Mod.bin | unverified | 0 |
| 3269723173 | 【涤风】调整废弃洞府和岛屿刷新几率 | Next+Mod.bin | unverified | 0 |
| 3269724372 | 【涤风】闭关悟道优化 | Next+Mod.bin | unverified | 0 |
| 3274405397 | 【炼器大修】更合理的炼器灵纹 | Next+Mod.bin | unverified | 0 |
| 3276415992 | 重制计划 Project Rebuild | Next+Mod.bin | unverified | 0 |
| 3276792844 | 【精调】量大管饱的古风立绘包（女） | Mod.bin | unverified | 0 |
| 3278719722 | 女角受击音效【建议带耳机】 | Next+Mod.bin | unverified | 0 |
| 3282436282 | 交易助手-ookmalvin | DLL+Mod.bin | unverified | 0 |
| 3286182757 | 五行工具库 | DLL+Next+Mod.bin | unverified | 0 |
| 3297953403 | 功法技能排序 | DLL+Mod.bin | unverified | 0 |
| 3299864795 | 顿悟系统v0.9.3 | DLL+Next+Mod.bin | unverified | 0 |
| 3307212344 | 海岛 | Next+Mod.bin | unverified | 0 |
| 3307370217 | 便利小工具（可修坏档和查看天赋） | DLL+Mod.bin | unverified | 0 |
| 3307786999 | NPC突破福泽 | Mod.bin | affected | 1 |
| 3310238506 | 不同境界每回合吸收灵气数量调整mod | Next+Mod.bin | affected | 2 |
| 3311567719 | 点击重置NPC兴趣喜好 | DLL+Mod.bin | unverified | 0 |
| 3313895172 | 功法突破面板优化 | DLL+Mod.bin | unverified | 0 |
| 3315858822 | 琴剑飘零的功法神通 | Next+Mod.bin | unverified | 0 |
| 3316694843 | 合欢韶华录 | DLL+Next+Mod.bin | unverified | 0 |
| 3319712174 | 炼器扩展-灵纹及器型 (0.2.2) | DLL+Next+Mod.bin | affected | 1 |
| 3323003855 | 星河特许令牌魔改版 | Next+Mod.bin | unverified | 0 |
| 3330658127 | 自由世界拓展--龙族mod V.0.91 | Next+Mod.bin | affected | 1 |
| 3334914771 | 【合理优化】超高质量的双修增强【重发】 | DLL+Mod.bin | affected | 1 |
| 3335111171 | 可滚动的论道条 | DLL+Mod.bin | unverified | 0 |
| 3335773793 | 多mod兼容 | DLL+Next+Mod.bin | affected | 3 |
| 3346390121 | 保送突破丹 | Next+Mod.bin | unverified | 0 |
| 3353662662 | 古剑传承 | Next+Mod.bin | unverified | 0 |
| 3355018954 | 【剧情】剑血浮生录-神教圣女 | DLL+Next+Mod.bin | unverified | 0 |
| 3356135322 | 平庸的散剑修 | Next+Mod.bin | unverified | 0 |
| 3361077462 | 天机宫剑法 | Next+Mod.bin | unverified | 0 |
| 3363203988 | 开局获得万魂殿功法，外加三个神通 | Next+Mod.bin | unverified | 0 |
| 3373214365 | 雾剑流派增强 | Next+Mod.bin | unverified | 0 |
| 3373688330 | 炼器灵纹修改2.0！ | Next+Mod.bin | affected | 1 |
| 3378973350 | 碧玕剑诀【让缠绕再次伟大】 | Next+Mod.bin | unverified | 0 |
| 3380894517 | 解锁药性(无需重开) | Next+Mod.bin | unverified | 0 |
| 3382586894 | 更多丹药草药 | DLL+Next+Mod.bin | unverified | 0 |
| 3407878521 | 更多截杀选项 | Next+Mod.bin | unverified | 0 |
| 3418132148 | 心斋优化（叠加效果提前生效） | DLL+Next+Mod.bin | unverified | 0 |
| 3419669207 | 金虹剑派dlc（含原版蓄势和金虹剑诀） | Next+Mod.bin | unverified | 0 |
| 3421924408 | 天才神修林家二小姐才不会在天机大比中挨揍 | Next+Mod.bin | unverified | 0 |
| 3428542602 | 越级战斗奖励天赋（战斗爽） | Next+Mod.bin | unverified | 0 |
| 3429614073 | 器系功法与神通、融合材料、分解法宝 | DLL+Next+Mod.bin | unverified | 0 |
| 3431661327 | 懒人插件 | DLL+Mod.bin | unverified | 0 |
| 3432064752 | 更强力的拍卖会 | Mod.bin | unverified | 0 |
| 3432065052 | 更舒适的拍卖会 | Mod.bin | unverified | 0 |
| 3433390543 | 丹道丹圣加强 | DLL+Next+Mod.bin | unverified | 0 |
| 3436157672 | 更多的流派-隐匿流 | Next+Mod.bin | unverified | 0 |
| 3441170441 | 【七品材料】X【灵界】X【万象熔炉】 | Next+Mod.bin | unverified | 0 |
| 3441300951 | 埋久UI库 v1.1 | DLL+Next+Mod.bin | unverified | 0 |
| 3441375659 | 阴阳域前置 | DLL+Next+Mod.bin | unverified | 0 |
| 3442413641 | 阴阳界正式版（1.3.2） | Next+Mod.bin | unverified | 0 |
| 3445646930 | 阴阳两仪云相现 | DLL+Next+Mod.bin | unverified | 0 |
| 3447098927 | 功能又多又强大的万象之心 | DLL+Next+Mod.bin | affected | 2 |
| 3448484029 | 传送石(TP) | Next+Mod.bin | unverified | 0 |
| 3448580633 | 海外岛屿优化 | Next+Mod.bin | unverified | 0 |
| 3448582315 | modNPC助力培养突破 | Next+Mod.bin | affected | 1 |
| 3448605471 | 固定回收商人 | DLL+Next+Mod.bin | affected | 2 |
| 3448769665 | 刷怪战斗组合包 | DLL+Next+Mod.bin | affected | 6 |
| 3454649680 | 九洲府V0.0.1 | DLL+Next+Mod.bin | affected | 1 |
| 3455688843 | 神识技能优化Mod | Next+Mod.bin | unverified | 0 |
| 3463947724 | 拼好贷 | DLL+Next+Mod.bin | unverified | 0 |
| 3472895042 | 交易助手(修复灵界支持) | DLL+Mod.bin | unverified | 0 |
| 3475619588 | 【剧情】天魔道圣女——魔心相眷 | DLL+Next+Mod.bin | unverified | 0 |
| 3482535732 | 九州巡礼[测试版] | DLL+Next+Mod.bin | affected | 6 |
| 3482875175 | 五行天罡触发五次五行剑 | Next+Mod.bin | unverified | 0 |
| 3483041022 | 南宫问雅，摸谁谁傻 | Next+Mod.bin | unverified | 0 |
| 3483911656 | 鬼附之体（神识流增强＋当前神识 指示器） | Next+Mod.bin | unverified | 0 |
| 3495550155 | 许墨心动态立绘Mod | Next+Mod.bin | unverified | 0 |
| 3497022961 | 日月星三才剑 | Next+Mod.bin | unverified | 0 |
| 3497720822 | 白泽工具库 | DLL+Next+Mod.bin | unverified | 0 |
| 3522774532 | 更多金手指与开局天赋 | Next+Mod.bin | unverified | 0 |
| 3525061294 | 更多开局天赋 | Next+Mod.bin | unverified | 0 |
| 3531767629 | 海上洞府遇到道侣剧情修改Mod | Next+Mod.bin | unverified | 0 |
| 3542058269 | 九州魔道扩展 | DLL+Next+Mod.bin | unverified | 0 |
| 3545188168 | 四时流转剑 | Next+Mod.bin | unverified | 0 |
| 3578100230 | 月寧的衡州半妖扩展 | DLL+Next+Mod.bin | unverified | 0 |
| 3582099627 | 多人战斗拓展v1.0.2 | DLL+Next+Mod.bin | affected | 6 |
| 3582221644 | 论道时每回合论点排序 | DLL+Mod.bin | unverified | 0 |
| 3595727004 | 无人工具库 | DLL+Mod.bin | unverified | 0 |
| 3608212034 | 玄阴小传（剧情类添加） | Next+Mod.bin | unverified | 0 |
| 3612097088 | 在宗门商店内可直接使用灵石 | DLL+Mod.bin | unverified | 0 |
| 3613761879 | 部分任务调整境界限制，速升境界用 | Next+Mod.bin | unverified | 0 |
| 3616956264 | 动态立绘（三） | Mod.bin | unverified | 0 |
| 3621839846 | 排序与整理 | DLL+Mod.bin | unverified | 0 |
| 3621875832 | 打不过就嗑药咯 | Next+Mod.bin | unverified | 0 |
| 3622190153 | 显示NPC修为 | DLL+Mod.bin | unverified | 0 |
| 3622456709 | 北神溟水真经 | Next+Mod.bin | unverified | 0 |
| 3622917723 | 天工极意 | DLL+Mod.bin | unverified | 0 |
| 3624992481 | 灵石为开 | DLL+Mod.bin | unverified | 0 |
| 3626647040 | 妙手巧域 | DLL+Mod.bin | unverified | 0 |
| 3630795106 | 多宝藏珍 | Next+Mod.bin | unverified | 0 |
| 3631016651 | 换宗门 | Next+Mod.bin | unverified | 0 |
| 3631856285 | 可以和道侣在野外双修 | Next+Mod.bin | unverified | 0 |
| 3633335854 | 天罡地煞真经 | Next+Mod.bin | unverified | 0 |
| 3633522752 | 更多的双修秘术效果 | DLL+Next+Mod.bin | unverified | 0 |
| 3645125840 | NPC反向表白 | Next+Mod.bin | unverified | 0 |
| 3645207508 | 传音符筛选增强 | DLL+Next+Mod.bin | unverified | 0 |
| 3645880414 | 更好的炼丹体验，随时汇出丹方再使用 | DLL+Next+Mod.bin | unverified | 0 |
| 3652574329 | 自动论道 v3.1.1 | DLL+Mod.bin | affected | 1 |
| 3684597362 | 采集加强 | DLL+Next+Mod.bin | unverified | 0 |
| 3684739317 | 智能搜索 | DLL+Mod.bin | unverified | 0 |
| 3688879126 | 智能炼丹助手 | DLL+Mod.bin | unverified | 0 |
| 3703869643 | 告示收购物品标记、兴趣物品标记 | DLL+Mod.bin | affected | 1 |
| 3717143265 | 《青元剑诀》(功法、神通、法宝、微剧情) | Next+Mod.bin | unverified | 0 |
| 3717960358 | 更多开局——传承 | Next+Mod.bin | unverified | 0 |
| 3742625761 | 【寻物志】交易寻物,炼丹采药,一眼锁定 | DLL+Mod.bin | unverified | 0 |
| 3749207040 | 丹器双绝 | DLL+Mod.bin | unverified | 0 |
| 3761003613 | 【动态立绘】天命归途-宁清秋 | Mod.bin | unverified | 0 |
| 3761136616 | 药材助手AI修复版（作者：游戏狂人） | DLL+Mod.bin | unverified | 0 |
| 3763971411 | 天道修仙系统 | DLL+Next+Mod.bin | unverified | 0 |
| 3764012494 | Gal风多人对话 | DLL+Next+Mod.bin | affected | 1 |
| 3766902945 | 九州前置 | DLL+Next+Mod.bin | unverified | 0 |
| 3768253434 | 更多的系统物品Mod | DLL+Next+Mod.bin | unverified | 0 |
| 3770559431 | 【告示整合】悬赏助手 | DLL+Mod.bin | unverified | 0 |
| 3771489460 | 诸道传承录 | DLL+Next+Mod.bin | unverified | 0 |
| 3773102591 | 【金虹有灵】金虹剑派-功法神通拓展 | DLL+Next+Mod.bin | unverified | 0 |
| 3774510110 | 一键终止提示条弹窗 | DLL+Mod.bin | unverified | 0 |
| 3777976955 | 更友好的炼丹（游戏狂人复刻修复版） | DLL+Next+Mod.bin | affected | 1 |
| 3781174232 | 等价交换—转化桌 | DLL+Mod.bin | unverified | 0 |
| 3782497847 | 功法融合炉（功法融合重制修复） | DLL+Mod.bin | unverified | 0 |
| 3788037851 | 【凡人原声带】音乐替换or示例 | DLL+Mod.bin | affected | 3 |
| 3800759391 | 仙界 | DLL+Mod.bin | affected | 3 |
| 3805991476 | 【金虹有灵】金虹剑派拓展-剧情 | DLL+Next+Mod.bin | unverified | 0 |
| 3815087244 | 《剑道天途》V0.5 | DLL+Next+Mod.bin | unverified | 0 |
| 3823251529 | 更丰富的NPC行动 | DLL+Mod.bin | affected | 6 |
| 3823255826 | 仙界NPC行动拓展 | DLL+Mod.bin | unverified | 0 |
| 3823256836 | 让灵界融进仙界 | DLL+Mod.bin | affected | 3 |
| 3828802048 | 【符仙拓展】符道通玄，万法归真 | DLL+Mod.bin | unverified | 0 |
| 3828916331 | 更多装备栏器道版 | DLL+Next+Mod.bin | affected | 1 |
| 3835137338 | 全支线任务提示V1.11 | Next+Mod.bin | unverified | 0 |
| 3838278687 | 万物编辑器（功法编辑器全新升级） | DLL+Next+Mod.bin | affected | 1 |
| 3849013050 | 白泽的灵兽框架 | DLL+Next+Mod.bin | unverified | 0 |

## 执行与验收

1. P0 先处理框架、缺失文件、插件加载和首条致命异常；记录修改前的 ZIP/目录备份。
2. 每个任务只改一个变量，重启游戏并保存新的 `LogOutput.log`。
3. 冲突类使用二分法；数据类先修 JSON；版本类先统一前置，不按文件名排序。
4. 内容和谐、资源缺失和游戏内功能需人工逐项测试，不能由静态扫描判定。
5. 只有复测通过且回滚点明确的任务才可标为 `verified`。
