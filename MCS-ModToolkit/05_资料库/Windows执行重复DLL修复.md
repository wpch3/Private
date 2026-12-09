# Windows 执行重复 DLL 修复（新手版）

> 本指南只执行 **4 个重复 DLL 的修复计划**，不会执行后面的“灵兽框架 / 月宁全流派二选一”。
>
> 默认先 dry-run，只检查、不修改。确认 4 个文件全部匹配后，才需要加 `-Apply` 真正执行。

## 1. 先记住三个位置

假设仓库解压在：

```text
D:\Private
```

那么本指南用到的文件是：

```text
D:\Private\MCS-ModToolkit\02_工作区\scripts\run_duplicate_repair.ps1
D:\Private\MCS-ModToolkit\05_资料库\首批重复DLL修复计划.json
D:\Private\MCS-ModToolkit\05_资料库\Windows执行重复DLL修复.md
```

你不需要手动找到 Python 脚本，PowerShell 入口会自动调用它。

## 2. 前置条件

1. 关闭《觅长生》和 Steam 下载。
2. 电脑已安装 Python 3。
   - 如果安装时勾选了 `Add Python to PATH`，通常直接可用。
   - 如果没有安装：打开 https://www.python.org/downloads/ ，下载 Python 3，安装时勾选 `Add Python to PATH`。
3. 不要删除工坊里的任何文件；本工具会先备份，再改名禁用。

## 3. 最简单的方法：双击运行

在 `MCS-ModToolkit` 文件夹根目录，直接双击：

```text
1_检查重复DLL.cmd
```

它会自动打开 PowerShell 并执行 dry-run，只检查、不修改。

如果 4 行都是 `[核对通过]`，再双击：

```text
2_执行重复DLL修复.cmd
```

按提示输入 `YES`。

需要回滚时双击：

```text
3_回滚重复DLL修复.cmd
```

然后粘贴之前保存的 `repair-record.json` 完整路径。

> 如果双击后提示 `ParserError`、`UnexpectedToken` 或中文乱码，可能是本地 `.ps1` 文件编码被改动过。请重新下载最新版，不要用记事本另存 `.ps1` 文件；新版脚本已带 Windows PowerShell 5.1 所需的 UTF-8 BOM。
>
> 如果提示 `python.exe: can't open file '...\\MCS-ModToolkit\\apply'`，是旧版启动脚本漏传了 Python 修复脚本的路径。该错误发生在检查阶段，未执行修复。请重新下载最新版，并先双击 `1_检查重复DLL.cmd`。

## 4. 手动打开 PowerShell

如果你更喜欢手动输入命令：

1. 打开 `MCS-ModToolkit` 文件夹。
2. 点击资源管理器上方地址栏，把路径改成 `powershell` 并回车。
3. 屏幕出现蓝色或黑色 PowerShell 窗口。

也可以：

- 在 `MCS-ModToolkit` 文件夹空白处按住 `Shift` + 鼠标右键；
- 选择“在此处打开 PowerShell 窗口”。

## 5. 第一步：dry-run，只检查不修改

在 PowerShell 中复制下面这一行，按回车：

```powershell
powershell -ExecutionPolicy Bypass -File ".\02_工作区\scripts\run_duplicate_repair.ps1"
```

脚本会尝试自动寻找 Steam 工坊目录。如果找到，会显示类似：

```text
工坊目录: D:\Steam\steamapps\workshop\content\1189490
修复计划: ...\首批重复DLL修复计划.json
```

如果没有自动找到，会提示你粘贴工坊路径。通常路径是：

```text
Steam\steamapps\workshop\content\1189490
```

你可以先在资源管理器里打开这个文件夹，再点击地址栏复制完整路径，粘贴到 PowerShell。

### 正常dry-run结果

应看到 4 行 `[核对通过]`，最后是：

```text
[dry-run] 未修改任何文件；确认后加 --apply。
dry-run 完成，没有修改任何文件。
```

如果出现 `SHA-256 不匹配`、`目标不存在` 或其他错误：

- **不要执行下一步；**
- 把完整输出发给我；
- 说明你的 Steam 工坊是否在非默认盘，或最近是否更新过这些 Mod。

## 6. 第二步：真正执行修复

确认 dry-run 的 4 行全部是 `[核对通过]` 后，复制下面这一行：

```powershell
powershell -ExecutionPolicy Bypass -File ".\02_工作区\scripts\run_duplicate_repair.ps1" -Apply
```

脚本会再次核对，然后提示：

```text
即将禁用 4 个旧 DLL，并保留备份。原文件不会被删除。
请输入 YES 继续
```

输入大写 `YES`，按回车。

### 执行成功会看到

```text
[完成] 已禁用 4 个重复 DLL，原文件已备份。
[记录] ...\.mcs-backups\...\duplicate-dlls\repair-record.json
[完成] 重复 DLL 修复已执行。
回滚记录: ...\repair-record.json
```

请把“回滚记录”那一行的完整路径复制保存好，后面如果出问题会用到。

## 7. 这次具体会禁用哪 4 个文件

| 工坊 ID | 文件 | 保留的版本 |
|---|---|---|
| `2989270221` | `plugins/HH_MaiJiu.dll` | `3018994631` 的 4.0.0 |
| `3022469099` | `plugins/HH_MaiJiu.dll` | `3018994631` 的 4.0.0 |
| `2989270221` | `plugins/ElementalMastery.dll` | `3018994631` 的 2.0.0 |
| `3022469099` | `plugins/MCSExtraTools.dll` | `2830211617` 的 1.3.6 |

文件不会被删除，只会改成类似：

```text
HH_MaiJiu.dll.mcs-disabled-20261207-......
```

BepInEx 不会加载这种改名后的文件。

## 8. 执行后做什么

1. 启动《觅长生》。
2. 进入一个场景，确认能正常进入游戏。
3. 关闭游戏。
4. 找到 BepInEx 日志，通常位于：

```text
工坊目录\2824349934\BepInEx\LogOutput.log
```

5. 搜索以下关键字，确认错误是否减少或消失：

```text
HH_MaiJiu
MCSExtraTools
Could not resolve type
Invalid type
```

**不要立刻执行第二个“不兼容二选一”计划。** 先复测这一次修改，避免同时改多个变量。

## 9. 如果出问题，如何回滚

在 PowerShell 中运行：

```powershell
powershell -ExecutionPolicy Bypass -File ".\02_工作区\scripts\run_duplicate_repair.ps1" -Rollback -RecordPath "把回滚记录路径粘贴在这里"
```

例如：

```powershell
powershell -ExecutionPolicy Bypass -File ".\02_工作区\scripts\run_duplicate_repair.ps1" -Rollback -RecordPath "D:\Steam\steamapps\workshop\content\1189490\.mcs-backups\20261207-123456-123456\duplicate-dlls\repair-record.json"
```

回滚后重启游戏即可。

## 10. 常见问题

### PowerShell 提示禁止运行脚本

使用本指南中的完整命令：

```powershell
powershell -ExecutionPolicy Bypass -File ".\02_工作区\scripts\run_duplicate_repair.ps1"
```

`-ExecutionPolicy Bypass` 只对这一次 PowerShell 进程生效，不会永久修改系统设置。

### 提示找不到 Python

安装 Python 3，并勾选 `Add Python to PATH`。安装后关闭 PowerShell，重新打开。

也可以显式指定 Python：

```powershell
powershell -ExecutionPolicy Bypass -File ".\02_工作区\scripts\run_duplicate_repair.ps1" -Python "C:\Python311\python.exe"
```

### 自动找到多个 Steam 库

脚本会列出编号。输入正确编号；如果不确定，可以先在资源管理器确认哪个目录包含 `1189490` 和多个数字子文件夹。

### dry-run 成功，但 apply 提示文件不存在

说明两次运行之间文件被 Steam 更新、移动或删除。不要强行执行，把输出发给我。

## 11. 相关文档

- 本文件：`05_资料库/Windows执行重复DLL修复.md`
- 修复计划：`05_资料库/首批重复DLL修复计划.json`
- 分析报告：`05_资料库/真实诊断第三轮分析.md`
- 后续二选一：`05_资料库/不兼容二选一决策.md`
