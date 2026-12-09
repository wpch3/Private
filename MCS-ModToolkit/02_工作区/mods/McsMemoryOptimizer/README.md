# McsMemoryOptimizer — 觅长生定时内存优化

## 功能

按真实时间间隔执行：

1. `GC.Collect` + 等待终结器 + 再次 `GC.Collect`；
2. 调用 Windows `EmptyWorkingSet` 裁剪**当前觅长生进程**的工作集；
3. 记录清理前后的工作集和耗时。

它不结束进程、不删除文件、不改存档、不安装 Harmony 补丁，也不缓存游戏对象。已移除旧版未实现的“分帧/弱缓存/日志过滤”占位代码，避免文档与实际能力不一致。

> 工作集裁剪只是把暂时不活跃的页交给 Windows，并非真正释放全部内存。游戏需要时会自动调回；清理过于频繁可能造成换页卡顿。

## 配置

文件：`BepInEx/config/MCS.MemoryOptimizer.cfg`

| Section / Key | 默认值 | 说明 |
|---|---:|---|
| `Memory / EnableAutoClean` | `true` | 启用定时清理 |
| `Memory / CleanIntervalSeconds` | `300` | 间隔秒数，最小 60 |
| `Memory / MinimumWorkingSetMB` | `512` | 工作集低于此值跳过；0 表示不按工作集跳过 |
| `Memory / SystemMemoryThresholdPercent` | `0` | 系统内存占用达到阈值才清理；0 表示每轮检查 |
| `Memory / SkipDuringBattle` | `true` | 战斗/斗法/擂台/突破场景跳过 |
| `Memory / LogCleanResults` | `true` | 实际清理或失败时输出一行结果 |

配置支持游戏内插件管理器热更新；损坏时回退安全默认值。

## 战斗保护

通过反射检查 `RoundManager.instance`，并检查当前场景名是否包含 `fight`、`battle`、`斗法`、`擂台`、`突破`。检测失败时按场景名降级判断，不阻止插件加载。

## 构建与部署

推荐纯 Python 入口：

```bash
python 02_工作区/scripts/build_mods.py build --mod memory --deploy \
  --game-path "D:/Steam/steamapps/common/觅长生"
```

只需 .NET SDK；项目会还原 .NET Framework 4.7.2 参考程序集。旧 DLL 自动备份到 `BepInEx/plugins/.mcs-backups/`。

也可以使用 MSBuild / Roslyn `csc` / Mono `mcs`，由 `build_mods.py` 自动发现或通过 `--compiler` 指定。

## 验证

1. 日志出现 `觅长生内存优化 ... 已加载`。
2. 默认等待约 5 分钟，出现 `定时清理完成：工作集 ...`。
3. 战斗中也等待一个间隔，确认日志没有执行清理。
4. 若出现 `EmptyWorkingSet 失败`，记录日志中的 WinError；游戏本身会继续运行。

## 安全边界

- 不承诺“零内存开销”：插件、配置和协程有少量固定常驻开销，但不缓存存档或游戏对象。
- 不清理系统待机列表，不调用需要管理员权限的 API。
- 不干预其他 Mod 的补丁或加载顺序。
