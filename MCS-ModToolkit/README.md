# MCS-ModToolkit — 觅长生 Mod 诊断、修复与自制工具集

面向觅长生（Steam AppID `1189490`）的多 Mod 诊断、工坊清点、兼容审计和三个自制 BepInEx 5 插件。工具优先用 Python 执行；构建和部署也可由 Python 驱动，不需要手工打开 Visual Studio。

## 先看结论

- **当前最紧急**：游戏卡死在“开始进入游戏”、进不了主界面（2026-12-10）。根因定位与一键排查入口见 [启动卡死诊断_20261210.md](05_资料库/启动卡死诊断_20261210.md)：双击 `4_排查启动卡死.cmd` 先禁用 3 个嫌疑插件（符仙拓展 0.36.2 / 万物编辑器 0.3.1 / 心境联动心情 1.4.0）验证，`5_还原启动卡死排查.cmd` 一键还原。
- `mod.bin` 是 .NET BinaryFormatter / MS-NRBF，**不是 JSON**。扫描器现在用纯 Python 只读解析，不会调用 .NET 反序列化或实例化类型。
- BepInEx 5 已按 GUID 和 `[BepInDependency]` 拓扑排序决定加载顺序。**改 DLL 文件名或目录不能控制加载顺序**；`McsModSorter` 现在是兼容审计工具，不再伪装成排序器。
- 三个插件已有功能实现，但当前沙箱没有 .NET/Mono 编译器，也没有游戏目录，因此**尚未完成 C# 编译、部署和游戏内验证**。
- 已取得两轮真实诊断包和首批 17 个 Mod 的真实文件；详见 [真实诊断首轮分析](05_资料库/真实诊断首轮分析.md)、[真实诊断第二轮分析](05_资料库/真实诊断第二轮分析.md)、[真实诊断第三轮分析](05_资料库/真实诊断第三轮分析.md) 与 [真实诊断修复队列](05_资料库/真实诊断修复队列.md)。已修正元数据解析器，形成可回滚的重复 DLL 修复计划；按用户“完成度更高、更有趣”的标准，[MCSQuanLiuPai/灵兽框架二选一](05_资料库/不兼容二选一决策.md)已选择保留月宁全流派。**尚未在用户真实工坊执行或游戏内复测。**

## 目录

| 分区 | 用途 |
|------|------|
| [`00_铁律区/RULES.md`](00_铁律区/RULES.md) | 部署、开发、兼容与安全红线 |
| [`01_思维区/`](01_思维区/) | 架构与关键设计决策 |
| [`02_工作区/scripts/`](02_工作区/scripts/) | Python 诊断包、扫描、审计、任务队列、构建与内存清理工具 |
| [`02_工作区/mods/`](02_工作区/mods/) | 三个 C# 插件源码 |
| [`02_工作区/scripts/tests/`](02_工作区/scripts/tests/) | 固定样例与回归测试 |
| [`04_记忆区/`](04_记忆区/) | 进度与问题清单 |
| [`05_资料库/`](05_资料库/) | 固定上游参考、版本依据与 400+ Mod 修复任务流 |
| [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) | 第三方参考与许可 |

## 快速开始

以下命令都在 `MCS-ModToolkit/` 目录执行。Python 工具仅使用标准库，建议 Python 3.9+。

### 0. 启动卡死专项（进不了主界面时先跑这个）

```powershell
# Windows 双击 4_排查启动卡死.cmd，或命令行：
python 02_工作区/scripts/boot_freeze_bisect.py disable --workshop-path "D:\steam\steamapps\workshop\content\1189490" --preset suspects --apply
# 启动游戏验证后，一键还原：
python 02_工作区/scripts/boot_freeze_bisect.py enable --workshop-path "D:\steam\steamapps\workshop\content\1189490" --all
```

先禁用嫌疑插件验证，再用 `bisect`（菜单里的“自动二分定位”）在几轮启动内找出唯一肇事 DLL。禁用只是把 DLL 改名为 `*.mcs-off`，改名前备份并校验 SHA-256，从不删除；框架目录 `2824349934`、`2824845357` 永不触碰。详见 [启动卡死诊断_20261210.md](05_资料库/启动卡死诊断_20261210.md)。

### 1. 一键采集诊断包并生成修复队列

```bash
python 02_工作区/scripts/collect_diagnostics.py \
  --game-path "D:/Steam/steamapps/common/觅长生" \
  --workshop-path "D:/Steam/steamapps/workshop/content/1189490" \
  --output "mcs-diagnostics" --zip
```

一条命令完成版本读取、Steam buildid、脱敏日志、工坊清点、活动 DLL SHA-256、Next/Config JSON 校验、工坊插件兼容审计和逐 Mod 任务队列。默认不复制第三方 DLL、存档或账号信息；自动发现失败时用 `--bepinex-path`、`--workshop-path`、`--managed-path`、`--log` 显式指定。

先打开 `mcs-diagnostics/summary.md`，再按 `repair-queue.md` 的 P0/P1 顺序处理。每个 Mod 在复测前都保持 `unverified` 或 `affected`，不会因静态扫描无错就标为已修复。完整流程见 [400+Mod修复任务流.md](05_资料库/400+Mod修复任务流.md)。

### 2. 诊断 BepInEx 日志

```bash
python 02_工作区/scripts/diagnose_log.py "BepInEx/LogOutput.log" -o 诊断报告.md
```

先看第一条 ERROR，后续很多是连锁反应。

### 3. 扫描工坊并输出清单

```bash
python 02_工作区/scripts/scan_workshop_mods.py \
  "D:/Steam/steamapps/workshop/content/1189490" \
  --scan-json --json mod_inventory.json -o mod_inventory.md
```

元数据优先级：`mod.bin`（NRBF）→ Next `modConfig.json` → Steam ACF → JSON manifest → DLL 文件名。ACF 只用于安装状态、大小、更新时间等辅助信息；没有可靠标题时显示“未知”，不会伪造作者。

### 4. 离线审计插件

```bash
python 02_工作区/scripts/compatibility_audit.py \
  --bepinex-path "D:/Steam/steamapps/workshop/content/1189490/2824349934/BepInEx" \
  --workshop-path "D:/Steam/steamapps/workshop/content/1189490" \
  --game-path "D:/Steam/steamapps/common/觅长生" \
  --check-references --json compatibility.json -o compatibility.md
```

检查重复 DLL、重复插件 GUID、依赖 GUID、不兼容声明、非 ASCII 路径和缺失程序集引用。指定 `--workshop-path` 后会同时扫描每个工坊 Mod 的 `plugins`，并输出 DLL SHA-256；只审计 BepInEx 目录会漏掉工坊内活动插件。脚本只读取 PE/CLI 元数据，不加载插件代码。

### 5. 保守修复 Next JSON

```bash
# 默认只预演，不修改文件
python 02_工作区/scripts/repair_next_json.py \
  "D:/Steam/steamapps/workshop/content/1189490" \
  --json json-repair-preview.json

# 人工抽查后，按单个 Mod 小批量执行；原文件备份到 .mcs-json-backups/<时间戳>/
python 02_工作区/scripts/repair_next_json.py \
  "D:/Steam/steamapps/workshop/content/1189490/2854135946" --apply
```

只处理字符串内非法控制字符、尾逗号和可识别的 GB18030/UTF-16 编码。`"..."` 等语义占位符、注释及修复后仍无法解析的文件会标记为 `manual`，不会猜值。JSON 严格校验无错也不等于游戏内功能正常。

### 6. 打包指定 Mod 的修复证据

需要把真实 DLL、Next 配置或地图 JSON 交给维护者时，不必上传全部 400+ Mod：

```bash
python 02_工作区/scripts/package_mod_evidence.py \
  --workshop-path "D:/Steam/steamapps/workshop/content/1189490" \
  --ids 2989270221 3018994631 3022469099 \
  --log "D:/Steam/steamapps/workshop/content/1189490/2824349934/BepInEx/LogOutput.log" \
  --output mod-evidence.zip
```

ZIP 只读所选工坊目录，使用相对路径并记录 SHA-256；跳过符号链接、备份目录、临时文件和常见凭据文件。日志只保留命中 ID 的上下文并脱敏用户目录/SteamID64。默认单文件 32 MiB、总包 512 MiB，超限文件会写入 manifest 的跳过原因。

Windows 也可直接运行 `02_工作区/scripts/collect_first_batch.ps1`，一次生成“修复前诊断 ZIP + 首批 Mod 证据 ZIP + SHA256SUMS.txt”。脚本只读，不修改游戏或工坊。

### 7. 修复前后静态回归对比

```bash
python 02_工作区/scripts/compare_diagnostics.py \
  --before mcs-diagnostics-before \
  --after mcs-diagnostics-after \
  --target-id 2989270221 \
  --output repair-comparison.md --json repair-comparison.json
```

对比日志错误签名、JSON 严格校验、审计错误、DLL 哈希和版本变化。`static_pass` 只表示没有静态回归，**永远不会自动标为 `verified`**；旧包程序集数为 0 或输入缺失时会返回 `static_incomplete`。

### 8. 用 Python 构建与部署

安装 .NET SDK 即可（不需要 Visual Studio）；项目会自动还原 .NET Framework 4.7.2 参考程序集。也支持 MSBuild、Roslyn `csc` 和 Mono `mcs`。

```bash
# 检查路径、引用和编译器
python 02_工作区/scripts/build_mods.py doctor \
  --game-path "D:/Steam/steamapps/common/觅长生"

# 构建全部，不部署
python 02_工作区/scripts/build_mods.py build --mod all \
  --game-path "D:/Steam/steamapps/common/觅长生"

# 构建并部署到 BepInEx/plugins；旧 DLL 自动备份到 .mcs-backups
python 02_工作区/scripts/build_mods.py build --mod all --deploy \
  --game-path "D:/Steam/steamapps/common/觅长生"
```

可用 `--mod memory|sorter|equip|all` 选择插件。显式路径优先于自动发现；路径含中文时会给出 BepInEx 已知路径问题警告。

### 9. Windows 定时内存清理

游戏内插件默认每 300 秒执行一次 GC + 工作集裁剪。若只想在游戏外运行 Python 版：

```powershell
python 02_工作区/scripts/memory_cleaner.py --process "觅长生.exe" --interval 300
# 只执行一次
python 02_工作区/scripts/memory_cleaner.py --once
```

`--threshold 85` 表示系统内存超过 85% 才清理；`--dry-run` 只预览。它只裁剪指定进程工作集，不结束进程、不删文件、不需要管理员。过频清理会造成重复换页，因此间隔最小 60 秒。

## 三个自制插件

| 插件 | GUID | 实际功能 |
|------|------|----------|
| `McsMemoryOptimizer` | `mcs.memoryoptimizer` | 定时 GC + `EmptyWorkingSet`，可设间隔、工作集阈值、系统内存阈值，战斗场景跳过 |
| `McsModSorter` | `mcs.modsorter` | 依赖/版本/环/不兼容审计、重复 DLL 检查、按真实 Harmony 目标方法列出多所有者重叠 |
| `McsEquipAll` | `mcs.equipall` | 按规则选择已学功法神通与背包装备，使用游戏装备 API，备份/还原基础 ID 数据 |

每个目录的 README 列出配置、安全边界和已知限制。

## 固定资料与版本依据

```bash
# 下载 22 个固定提交/标签的上游文本资料，并生成 SHA-256 清单
python 02_工作区/scripts/fetch_references.py
# 离线校验资料是否被修改
python 02_工作区/scripts/fetch_references.py --verify
```

资料涵盖 Next、BepInEx 5、Harmony、游戏 API 和两类具体修复案例，不包含游戏或工坊二进制。版本结论与“最新版不等于兼容版”的注意事项见 [版本与修复依据.md](05_资料库/版本与修复依据.md)。

## 测试

```bash
python -m unittest discover -s 02_工作区/scripts/tests -v
```

测试覆盖真实 `mod.bin` 样例、损坏 NRBF、ACF 解析、元数据优先级、精确缺口匹配、JSON 编码/校验/保守修复、工坊活动 DLL 审计与哈希、指定 Mod 证据打包、修复前后回归对比、合成 .NET 元数据、诊断包脱敏、修复队列、构建 dry-run、部署备份和非 Windows 平台拒绝逻辑。测试通过不等于插件已在游戏中验证。

## 部署红线

1. 游戏、工坊和 Mod 路径尽量全英文；中文路径可能触发 BepInEx/Harmony 问题。
2. 不要覆盖工坊 `2824349934/BepInEx` 的框架文件；只部署自制插件到 `plugins/`。
3. 不把存档、账号、个人 SteamID 或个人日志提交到仓库；扫描/审计报告可能包含本机路径，分享前先脱敏。
4. 游戏大更新后重新跑诊断、扫描、审计，并验证三个插件。

## 许可

第三方参考和固定样例的来源与许可见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。游戏版权归原权利人所有；自有代码的再分发方式以仓库授权文件为准。
