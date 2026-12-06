# McsMemoryOptimizer — 觅长生内存优化 Mod

## 功能

在 400+ Mod 环境下降低内存占用与加载压力，**本插件自身零额外常驻内存开销**。

通过四种轻量策略降低整体内存压力（详见 [思维区/架构分析.md D2](../../01_思维区/架构分析.md)）：

1. **日志降噪**：过滤低价值日志，减少字符串分配与磁盘 IO。
2. **分帧处理**：将批量结算等重负载操作拆到多帧执行，降低单帧内存峰值与卡顿。
3. **有界弱引用缓存**：对高频访问数据做有界缓存，用 `WeakReference` 让 GC 可回收，不阻止垃圾回收，超限淘汰最久未访问。
4. **延迟加载框架**：非必要资源首次使用时才加载（补丁挂载点预留）。

## 配置项（全部可自定义，游戏内按 F1 插件管理器修改，或手改 cfg）

配置文件路径：`BepInEx/config/MCS.MemoryOptimizer.cfg`

| 配置 | 默认值 | 说明 |
|------|--------|------|
| 启用日志降噪 | 开 | 过滤低价值日志，开启不影响功能 |
| 启用分帧处理 | 开 | 重负载操作拆多帧，降低峰值内存 |
| 分帧每批条目数 | 50 | 每帧处理条目数，越小越平滑越慢 |
| 启用弱引用缓存 | 开 | 高频数据有界弱引用缓存 |
| 弱引用缓存上限 | 2000 | 超限淘汰最久未访问，0=不限（不建议） |

## 编译

1. 用 Visual Studio 打开 `McsMemoryOptimizer.csproj`。
2. 设置环境变量 `McsPath` 指向觅长生游戏根目录（或在 csproj 里改 HintPath）。
3. 引用的程序集：
   - BepInEx：`$(McsPath)\BepInEx\core\BepInEx.dll`、`0Harmony.dll`
   - 游戏：`$(McsPath)\觅长生_Data\Managed\` 下的 `UnityEngine.dll`、`UnityEngine.CoreModule.dll`、`UnityEngine.UI.dll`、`Assembly-CSharp.dll`、`Newtonsoft.Json.dll`
4. 编译 Release，输出 `McsMemoryOptimizer.dll`。

## 部署

1. 把 `McsMemoryOptimizer.dll` 复制到 `BepInEx/plugins/`。
2. 重启游戏。
3. 在 `BepInEx/LogOutput.log` 搜索 `觅长生内存优化`，确认出现 `加载完成`。

## 补丁说明

- 当前版本的补丁目标（`PatchTargets`）为**框架预留**，需根据反编译 `Assembly-CSharp.dll` 确认实际的批量结算 / 主循环方法名后填入。
- 所有补丁通过 `TryPatch` 安全挂载：目标方法不存在或签名变化时只记警告跳过，**不会引发崩溃**。
- 分帧处理逻辑（`FrameSplitProcess`）已实现，补丁挂上后即可生效。

## 设计红线

- 不在战斗循环、NPC 结算等热路径分配大对象。
- 不缓存整个存档的深拷贝。
- 弱引用缓存保证 GC 可回收，不阻止垃圾回收。
- 配置损坏时回退默认值，不阻塞启动。
