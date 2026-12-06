# 工作区 — 正在开发的脚本与 Mod

> 本区存放正在开发的工具脚本与自制 Mod 源码。构建产物（dll）不入 Git。

## scripts/ — 工具脚本

| 脚本 | 用途 | 运行环境 |
|------|------|----------|
| [diagnose_log.py](scripts/diagnose_log.py) | 解析 LogOutput.log，分类报错并输出修复报告 | Python 3（纯标准库） |
| [scan_workshop_mods.py](scripts/scan_workshop_mods.py) | 扫描工坊 Mod 库，分类 + 缺口分析 | Python 3（纯标准库） |

两个脚本均无需安装第三方依赖，直接 `python xxx.py` 运行。

## mods/ — 自制 Mod 源码

每个 Mod 是一个独立的 C# / .NET 项目，用 Visual Studio 打开 `.csproj` 编译。

| Mod | 用途 | 状态 |
|-----|------|------|
| [McsMemoryOptimizer](mods/McsMemoryOptimizer/) | 内存优化，降低多 Mod 环境下的内存与加载压力 | 骨架完成 |
| [McsModSorter](mods/McsModSorter/) | Mod 自动排序，按依赖拓扑排序加载 | 骨架完成 |
| [McsEquipAll](mods/McsEquipAll/) | 一键装备所有功法神通与装备 | 骨架完成 |

### 编译与部署通用步骤

1. 用 Visual Studio 打开对应 `.csproj`。
2. 按各 Mod README 的引用清单，添加游戏与 BepInEx 程序集引用。
3. 编译（Release，Any CPU / x64 匹配游戏架构）。
4. 把生成的 dll 复制到 `BepInEx/plugins/`。
5. 重启游戏，在 `LogOutput.log` 搜索 Mod 名，确认 `Plugin [名称] is loaded!`。

详细编译说明见各 Mod 目录下的 README。
