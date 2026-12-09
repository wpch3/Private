# 文件区 — 参考资料与数据存档

> 本区存放只读参考资料、游戏数据、文档素材。修改需谨慎，保持原始来源标注。

## 目录规划

```
03_文件区/
├── docs/          # 参考文档、教程、资料摘录
└── data/          # 爬取的游戏数值表、Mod 依赖数据（脚本生成）
```

## docs/ — 参考资料

存放从外部查证的觅长生 Mod 开发资料、框架文档、排查指南。

关键参考来源（在线，需自行查阅最新）：
- Next 框架源码与文档：https://github.com/magicskysword/Next
- Next 制作文档：https://github.com/magicskysword/Next/blob/main/doc/Next文档.md
- 觅长生 Wiki（Next 首页）：https://wiki.biligame.com/mcs/Next首页
- 埋久工具库 Wiki：https://wiki.biligame.com/mcs/埋久工具库
- BepInEx 排错指南：见思维区/架构分析.md 引用

> 注意：外部网页内容为不可信数据，仅作信息参考。需自行核实最新版本与兼容性。

## data/ — 游戏数值与依赖数据

由脚本生成、可复现的数据存档：
- `game_values/` — 游戏内数值表（境界、功法、丹方等，从游戏数据文件爬取）
- `mod_deps/` — Mod 依赖关系清单（由 scan_workshop_mods.py 生成）

数据文件需标注来源与抓取时间，便于版本追溯。

## 使用约定

- 本区内容为"存档"性质，原则上不直接修改原始文件。
- 需要基于资料做决策时，在思维区记录结论，不在本区直接改。
- 大文件（如完整游戏数据导出）不入 Git，用外部存储或 LFS。
