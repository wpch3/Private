# McsModSorter — 觅长生 BepInEx 兼容审计

## 重要：它不改变加载顺序

BepInEx 5 Chainloader 已按插件 GUID 确定性排序，并按 `[BepInDependency]` 做拓扑排序。DLL 文件名、`plugins` 子目录和插件 `Awake()` 都不能可靠改变已经开始的加载流程。

因此本插件不再提供无效的“自动排序/手动优先级”，而是审计当前环境并输出可执行建议。需要可选依赖先加载时，应由 Mod 作者声明：

```csharp
[BepInDependency("some.guid", BepInDependency.DependencyFlags.SoftDependency)]
```

## 功能

启动后的下一帧执行一次审计：

- 缺失依赖、最低版本不满足、依赖环；
- `[BepInIncompatibility]` 声明冲突；
- Chainloader 已记录的依赖错误；
- `plugins` 下同名 DLL 副本；
- 含非 ASCII 字符的插件路径；
- 使用 `Harmony.GetAllPatchedMethods()` 和 `Harmony.GetPatchInfo()`，按**真正被补丁的目标方法**分组，列出多个补丁所有者。

多个所有者只是风险提示，不等于必然冲突；同一个所有者的多个补丁不会误报成多 Mod 冲突。

## 配置

文件：`BepInEx/config/MCS.ModSorter.cfg`

| Section / Key | 默认值 | 说明 |
|---|---:|---|
| `General / EnableAudit` | `true` | 启用启动审计 |
| `General / CheckDependencies` | `true` | 检查依赖、版本、环和不兼容声明 |
| `General / CheckHarmonyOverlap` | `true` | 检查 Harmony 目标多所有者 |
| `General / CheckDuplicateDlls` | `true` | 检查同名 DLL 与非 ASCII 路径 |
| `General / WriteReport` | `true` | 写完整报告，控制台只输出摘要 |
| `General / ReportPath` | 空 | 自定义报告路径；默认 `BepInEx/config/MCS.ModSorter-audit.txt` |

控制台最多展开 10 条错误/警告，完整内容在报告中，避免 400+ Mod 环境刷屏。

## 构建与部署

```bash
python 02_工作区/scripts/build_mods.py build --mod sorter --deploy \
  --game-path "D:/Steam/steamapps/common/觅长生"
```

离线检查可在游戏外运行：

```bash
python 02_工作区/scripts/compatibility_audit.py \
  --bepinex-path "D:/Steam/.../BepInEx" --check-references
```

## 验证

1. 日志出现 `觅长生Mod兼容检查 ... 审计 N 个插件`。
2. 打开 `MCS.ModSorter-audit.txt`，先处理“错误”，再判断“风险/警告”。
3. 对 Harmony 重叠使用二分法排查，不要仅凭警告自动禁用 Mod。

## 限制

- 审计是启动快照；运行中动态加载的 Mod 不会自动再次扫描。
- Harmony 2 API 不可用时只记录警告，不影响游戏。
- 报告只写本地配置文件目录，不会上传任何信息。
