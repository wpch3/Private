# 工作区 — Python 工具与自制 Mod 源码

构建产物默认写入 `MCS-ModToolkit/build/mods/`，不入 Git。临时分析文件应放在仓库外或已忽略目录。

## scripts/

| 脚本 | 用途 | 依赖 |
|------|------|------|
| [collect_diagnostics.py](scripts/collect_diagnostics.py) | 一键采集脱敏诊断包、版本、清单、审计与修复队列 | Python 标准库 |
| [build_repair_queue.py](scripts/build_repair_queue.py) | 将诊断包转成逐 Mod 优先级任务与全量覆盖表 | Python 标准库 |
| [compare_diagnostics.py](scripts/compare_diagnostics.py) | 对比修复前后诊断包，检查新增错误、JSON、DLL 哈希和版本变化 | Python 标准库 |
| [package_mod_evidence.py](scripts/package_mod_evidence.py) | 只读打包指定工坊 Mod、SHA-256 和脱敏日志摘录 | Python 标准库 |
| [evidence_transfer.py](scripts/evidence_transfer.py) | 大型证据 ZIP 分卷、SHA-256 校验与原子合并 | Python 标准库 |
| [repair_duplicate_dlls.py](scripts/repair_duplicate_dlls.py) | 按哈希计划禁用重复 DLL；备份、dry-run、回滚 | Python 标准库 |
| [run_duplicate_repair.ps1](scripts/run_duplicate_repair.ps1) | Windows 新手入口：自动找工坊、dry-run、确认后 apply、打印回滚命令 | PowerShell 5+ + Python 3 |
| [Windows 新手指南](../05_资料库/Windows执行重复DLL修复.md) | 双击 `.cmd` 或手动 PowerShell 的完整步骤、回滚与排错 | 文本指南 |
| [fetch_references.py](scripts/fetch_references.py) | 下载/离线校验固定 GitHub 上游资料 | Python 标准库 + GitHub |
| [diagnose_log.py](scripts/diagnose_log.py) | BepInEx 日志分类与修复建议 | Python 标准库 |
| [scan_workshop_mods.py](scripts/scan_workshop_mods.py) | NRBF `mod.bin` 扫描、分类、缺口分析、JSON 校验 | Python 标准库 |
| [nrbf.py](scripts/nrbf.py) | 只读 MS-NRBF 子集解析器 | Python 标准库 |
| [compatibility_audit.py](scripts/compatibility_audit.py) | 离线插件兼容审计；可同时扫描工坊各 Mod 的 `plugins` | Python 标准库 |
| [repair_next_json.py](scripts/repair_next_json.py) | Next JSON 控制字符/尾逗号/旧编码保守修复；默认 dry-run，写入前备份 | Python 标准库 |
| [dotnet_metadata.py](scripts/dotnet_metadata.py) | PE/CLI 元数据只读解析 | Python 标准库 |
| [build_mods.py](scripts/build_mods.py) | 自动发现游戏/BepInEx/编译器，构建并可选部署 | Python + .NET SDK/MSBuild/Mono |
| [memory_cleaner.py](scripts/memory_cleaner.py) | Windows 定时工作集清理 | Python + Windows |
| [collect_first_batch.ps1](scripts/collect_first_batch.ps1) | 一次生成修复前诊断 ZIP、首批 Mod 证据 ZIP 与 SHA-256 清单 | PowerShell 5+ + Python |

常用命令：

```bash
python scripts/collect_diagnostics.py --game-path "D:/Steam/steamapps/common/觅长生" --output mcs-diagnostics --zip
python scripts/build_repair_queue.py --bundle mcs-diagnostics
python scripts/compare_diagnostics.py --before mcs-diagnostics-before --after mcs-diagnostics-after --target-id 2989270221 --output repair-comparison.md --json repair-comparison.json
python scripts/package_mod_evidence.py --workshop-path "D:/Steam/steamapps/workshop/content/1189490" --ids 2989270221 3018994631 3022469099 --log "BepInEx/LogOutput.log" --output mod-evidence.zip
python scripts/repair_duplicate_dlls.py apply --workshop-path "D:/Steam/steamapps/workshop/content/1189490" --plan "../05_资料库/首批重复DLL修复计划.json"
# Windows 新手入口：默认 dry-run；确认后加 -Apply
powershell -ExecutionPolicy Bypass -File ".\02_工作区\scripts\run_duplicate_repair.ps1"
powershell -ExecutionPolicy Bypass -File ".\02_工作区\scripts\run_duplicate_repair.ps1" -Apply
python scripts/fetch_references.py --verify
python scripts/scan_workshop_mods.py "D:/Steam/steamapps/workshop/content/1189490" --scan-json
python scripts/compatibility_audit.py --bepinex-path "D:/Steam/.../BepInEx" --workshop-path "D:/Steam/steamapps/workshop/content/1189490" --check-references
python scripts/repair_next_json.py "D:/Steam/steamapps/workshop/content/1189490" --json json-repair-preview.json
# 人工检查 preview 后，按 Mod 小批量执行；每个被修改文件都会先备份
python scripts/repair_next_json.py "D:/Steam/steamapps/workshop/content/1189490/2854135946" --apply
python scripts/build_mods.py doctor --game-path "D:/Steam/steamapps/common/觅长生"
python scripts/build_mods.py build --mod all --deploy --game-path "D:/Steam/steamapps/common/觅长生"
python scripts/memory_cleaner.py --once
```

## mods/

| Mod | 用途 | 当前状态 |
|-----|------|----------|
| [McsMemoryOptimizer](mods/McsMemoryOptimizer/) | 定时 GC 与工作集清理 | 功能实现完成，待本机编译/游戏验证 |
| [McsModSorter](mods/McsModSorter/) | BepInEx 兼容与 Harmony 重叠审计 | 功能实现完成，待本机编译/游戏验证 |
| [McsEquipAll](mods/McsEquipAll/) | 一键功法、神通、装备与备份还原 | 功能实现完成，待本机编译/游戏验证 |

## 通用构建/部署

1. 安装 .NET SDK（无需 Visual Studio），或使用已有 MSBuild / Mono。
2. 运行 `python scripts/build_mods.py doctor --game-path <游戏根目录>`。
3. 运行 `python scripts/build_mods.py build --mod all --deploy --game-path <游戏根目录>`。
4. 重启游戏，在 `BepInEx/LogOutput.log` 搜索插件名。
5. 若构建失败，查看终端第一条错误；脚本不会把“未找到编译器”伪装成构建成功。

## 测试

```bash
python -m unittest discover -s scripts/tests -v
```

C# 源码另做了语法树解析与项目 XML 校验，但沙箱缺少 .NET/Mono，仍不能替代真实编译。
