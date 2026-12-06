# MCS-ModToolkit — 觅长生 Mod 修复与自制工具集

> 针对觅长生（AppID 1189490）400+ Mod 的崩溃修复、兼容优化、自制 Mod 工程。
> 基于 BepInEx 5.x + Next 框架，全部工具与源码在此仓库分区分管理。

## 目录结构（五区分区管理）

| 分区 | 路径 | 用途 |
|------|------|------|
| **铁律区** | [`00_铁律区/`](00_铁律区/) | 不可违反的红线、约定、开发铁律，动任何代码前必读 |
| **思维区** | [`01_思维区/`](01_思维区/) | 架构分析、设计思路、决策记录，理解"为什么这样做" |
| **工作区** | [`02_工作区/`](02_工作区/) | 正在开发的脚本、Mod 源码、构建产物 |
| **文件区** | [`03_文件区/`](03_文件区/) | 参考资料、游戏数据、文档素材（只读存档） |
| **记忆区** | [`04_记忆区/`](04_记忆区/) | 进度记录、问题清单、日志归档（持续更新） |

## 快速开始

### 1. 诊断你的崩溃日志

```bash
python 02_工作区/scripts/diagnose_log.py <你的LogOutput.log路径>
# 或指定输出
python 02_工作区/scripts/diagnose_log.py D:/steam/.../LogOutput.log -o 诊断报告.md
```

会输出分类修复报告，覆盖日志中全部报错，按严重度排列，附修复建议。

### 2. 扫描你的工坊 Mod 库

```bash
python 02_工作区/scripts/scan_workshop_mods.py "D:/steam/steamapps/workshop/content/1189490"
# 额外扫描 Next JSON 配置损坏
python 02_工作区/scripts/scan_workshop_mods.py "D:/steam/steamapps/workshop/content/1189490" --scan-json
```

输出分类清单 + 缺口分析（缺什么类型、该下载或自制什么）。

### 3. 构建自制 Mod

三个自制 Mod 源码在 [`02_工作区/mods/`](02_工作区/mods/)：

- **McsMemoryOptimizer** — 内存优化，降低 400+ Mod 的内存与加载压力
- **McsModSorter** — Mod 自动排序，按依赖拓扑排序加载，减少冲突闪退
- **McsEquipAll** — 装备所有功法神通与装备

每个 Mod 目录下有独立 README，说明编译与部署方法。详见 [思维区/架构分析.md](01_思维区/架构分析.md)。

## 当前状态

详见 [记忆区/进度.md](04_记忆区/进度.md) 与 [记忆区/问题清单.md](04_记忆区/问题清单.md)。

## 技术栈

- 日志诊断 / 工坊扫描：Python 3（纯标准库，无需安装依赖）
- 自制 Mod：C# / .NET，BepInEx 插件（DLL），Harmony 补丁

## 许可

工具脚本：MIT。Mod 源码：仅用于个人学习与自制 Mod，游戏版权归开发商所有。
