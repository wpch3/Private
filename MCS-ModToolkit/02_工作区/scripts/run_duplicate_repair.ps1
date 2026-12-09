[CmdletBinding()]
param(
    [string]$WorkshopPath = "",

    [switch]$Apply,

    [switch]$Rollback,

    [string]$RecordPath = "",

    [string]$Python = "python"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$script:PythonExe = ""
$script:PythonPrefixArgs = @()

function Initialize-Python {
    $candidates = @()
    if (-not [string]::IsNullOrWhiteSpace($Python)) {
        $candidates += $Python
    }
    $candidates += @("python", "python3", "py")

    foreach ($name in ($candidates | Select-Object -Unique)) {
        $command = Get-Command $name -ErrorAction SilentlyContinue
        if ($null -eq $command) {
            continue
        }

        $executable = $command.Source
        if ([string]::IsNullOrWhiteSpace($executable)) {
            $executable = $command.Path
        }
        if ([string]::IsNullOrWhiteSpace($executable)) {
            continue
        }

        $prefix = @()
        if ($command.Name -eq "py" -or $command.Name -eq "py.exe") {
            $prefix = @("-3")
        }

        try {
            & $executable @prefix --version 2>$null | Out-Null
            if ($LASTEXITCODE -eq 0) {
                $script:PythonExe = $executable
                $script:PythonPrefixArgs = $prefix
                return
            }
        }
        catch {
            # Try the next candidate.
        }
    }

    throw @"
未找到可用的 Python 3。

请先安装 Python 3：
https://www.python.org/downloads/

安装时务必勾选 “Add Python to PATH”，安装完成后重新打开 PowerShell。
也可以在命令中显式指定 Python，例如：
  -Python "C:\Python311\python.exe"
"@
}

function Invoke-Python {
    param([string[]]$PythonArgs)

    & $script:PythonExe @script:PythonPrefixArgs $repairScript @PythonArgs
    if ($LASTEXITCODE -ne 0) {
        throw "Python 命令失败，退出码 $LASTEXITCODE。请保留上方输出并停止操作。"
    }
}

function Get-SteamLibraryPaths {
    $steamRoots = New-Object System.Collections.Generic.List[string]

    $registryKeys = @(
        "HKCU:\Software\Valve\Steam",
        "HKLM:\SOFTWARE\WOW6432Node\Valve\Steam",
        "HKLM:\SOFTWARE\Valve\Steam"
    )
    foreach ($key in $registryKeys) {
        if (-not (Test-Path -LiteralPath $key)) {
            continue
        }
        $item = Get-ItemProperty -LiteralPath $key -ErrorAction SilentlyContinue
        if ($null -ne $item) {
            foreach ($propertyName in @("SteamPath", "InstallPath")) {
                $property = $item.PSObject.Properties[$propertyName]
                if ($null -eq $property) {
                    continue
                }
                $value = $property.Value
                if (-not [string]::IsNullOrWhiteSpace($value)) {
                    $steamRoots.Add($value)
                }
            }
        }
    }

    $programFilesX86 = ${env:ProgramFiles(x86)}
    $programFiles = $env:ProgramFiles
    if (-not [string]::IsNullOrWhiteSpace($programFilesX86)) {
        $steamRoots.Add((Join-Path $programFilesX86 "Steam"))
    }
    if (-not [string]::IsNullOrWhiteSpace($programFiles)) {
        $steamRoots.Add((Join-Path $programFiles "Steam"))
    }

    $libraries = New-Object System.Collections.Generic.List[string]
    foreach ($root in $steamRoots) {
        if (-not (Test-Path -LiteralPath $root -PathType Container)) {
            continue
        }
        $libraries.Add($root)

        $vdfPath = Join-Path $root "steamapps\libraryfolders.vdf"
        if (-not (Test-Path -LiteralPath $vdfPath -PathType Leaf)) {
            continue
        }

        $text = Get-Content -LiteralPath $vdfPath -Raw -Encoding UTF8
        foreach ($match in [regex]::Matches($text, '"path"\s+"([^"]+)"')) {
            $libraries.Add($match.Groups[1].Value.Replace('\\', '\'))
        }
        foreach ($match in [regex]::Matches($text, '(?m)^\s*"\d+"\s+"([^"]+)"')) {
            $libraries.Add($match.Groups[1].Value.Replace('\\', '\'))
        }
    }

    return @($libraries | Where-Object { -not [string]::IsNullOrWhiteSpace($_) } |
        ForEach-Object { [System.IO.Path]::GetFullPath($_) } | Sort-Object -Unique)
}

function Resolve-WorkshopPath {
    if (-not [string]::IsNullOrWhiteSpace($WorkshopPath)) {
        $candidate = [System.IO.Path]::GetFullPath($WorkshopPath)
        if (-not (Test-Path -LiteralPath $candidate -PathType Container)) {
            throw "WorkshopPath 不存在: $candidate"
        }
        return $candidate
    }

    $candidates = New-Object System.Collections.Generic.List[string]
    foreach ($library in (Get-SteamLibraryPaths)) {
        $candidate = Join-Path $library "steamapps\workshop\content\1189490"
        if (Test-Path -LiteralPath $candidate -PathType Container) {
            $candidates.Add($candidate)
        }
    }

    $unique = @($candidates | Sort-Object -Unique)
    if ($unique.Count -eq 1) {
        return $unique[0]
    }

    Write-Host ""
    Write-Host "自动检测到 $($unique.Count) 个觅长生工坊目录：" -ForegroundColor Yellow
    for ($index = 0; $index -lt $unique.Count; $index++) {
        Write-Host ("  [{0}] {1}" -f ($index + 1), $unique[$index])
    }

    if ($unique.Count -gt 1) {
        $selection = Read-Host "请输入编号；也可以直接粘贴完整工坊路径"
        $number = 0
        if ([int]::TryParse($selection, [ref]$number) -and $number -ge 1 -and $number -le $unique.Count) {
            return $unique[$number - 1]
        }
        if (-not [string]::IsNullOrWhiteSpace($selection)) {
            $candidate = [System.IO.Path]::GetFullPath($selection)
            if (Test-Path -LiteralPath $candidate -PathType Container) {
                return $candidate
            }
        }
        throw "无法识别所选工坊目录。"
    }

    Write-Host ""
    Write-Host "通常是：Steam\steamapps\workshop\content\1189490" -ForegroundColor Cyan
    $entered = Read-Host "请粘贴觅长生工坊目录的完整路径"
    if ([string]::IsNullOrWhiteSpace($entered)) {
        throw "没有输入工坊路径，已取消。"
    }
    $candidate = [System.IO.Path]::GetFullPath($entered)
    if (-not (Test-Path -LiteralPath $candidate -PathType Container)) {
        throw "WorkshopPath 不存在: $candidate"
    }
    return $candidate
}

function Get-NewestRepairRecord {
    param([string]$WorkshopRoot)

    $backupRoot = Join-Path $WorkshopRoot ".mcs-backups"
    if (-not (Test-Path -LiteralPath $backupRoot -PathType Container)) {
        return $null
    }
    return Get-ChildItem -LiteralPath $backupRoot -Filter "repair-record.json" -Recurse -File -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending | Select-Object -First 1
}

$repairScript = Join-Path $PSScriptRoot "repair_duplicate_dlls.py"
$toolkitRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$planPath = Join-Path $toolkitRoot "05_资料库\首批重复DLL修复计划.json"
$runCommandDisplay = $PSCommandPath

if (-not (Test-Path -LiteralPath $repairScript -PathType Leaf)) {
    throw "找不到修复脚本: $repairScript"
}

Initialize-Python

if ($Rollback) {
    if ([string]::IsNullOrWhiteSpace($RecordPath)) {
        throw "回滚时必须提供 -RecordPath。"
    }
    if (-not (Test-Path -LiteralPath $RecordPath -PathType Leaf)) {
        throw "找不到回滚记录: $RecordPath"
    }

    Write-Host "[回滚] 正在恢复 repair-record.json 中记录的 DLL..." -ForegroundColor Yellow
    Invoke-Python @("rollback", "--record", $RecordPath)
    Write-Host "[完成] 已回滚。请重启游戏复测。" -ForegroundColor Green
    return
}

if (-not (Test-Path -LiteralPath $planPath -PathType Leaf)) {
    throw "找不到修复计划: $planPath"
}

$resolvedWorkshop = Resolve-WorkshopPath

Write-Host ""
Write-Host "工坊目录: $resolvedWorkshop" -ForegroundColor Cyan
Write-Host "修复计划: $planPath" -ForegroundColor Cyan
Write-Host ""

Write-Host "[1/2] 先做 dry-run，只核对文件，不修改任何内容..." -ForegroundColor Yellow
Invoke-Python @("apply", "--workshop-path", $resolvedWorkshop, "--plan", $planPath)

if (-not $Apply) {
    Write-Host ""
    Write-Host "dry-run 完成，没有修改任何文件。" -ForegroundColor Green
    Write-Host "如果上面 4 行都是 [核对通过]，请重新运行本脚本并加 -Apply："
    Write-Host "  powershell -ExecutionPolicy Bypass -File `"$runCommandDisplay`" -Apply"
    return
}

Write-Host ""
Write-Host "即将禁用 4 个旧 DLL，并保留备份。原文件不会被删除。" -ForegroundColor Yellow
$confirmation = Read-Host "请输入 YES 继续"
if ($confirmation -ne "YES") {
    Write-Host "已取消，没有修改任何文件。"
    return
}

Write-Host "[2/2] 正在备份并禁用重复 DLL..." -ForegroundColor Yellow
Invoke-Python @("apply", "--workshop-path", $resolvedWorkshop, "--plan", $planPath, "--apply")

$record = Get-NewestRepairRecord -WorkshopRoot $resolvedWorkshop
Write-Host ""
Write-Host "[完成] 重复 DLL 修复已执行。" -ForegroundColor Green
if ($null -ne $record) {
    Write-Host "回滚记录: $($record.FullName)"
    Write-Host ""
    Write-Host "如果游戏出现新增问题，用下面的命令回滚："
    Write-Host "  powershell -ExecutionPolicy Bypass -File `"$runCommandDisplay`" -Rollback -RecordPath `"$($record.FullName)`""
}
Write-Host ""
Write-Host "现在请启动游戏，先检查 HH_MaiJiu / MCSExtraTools 错误是否消失。"
Write-Host "不要立刻执行第二个“不兼容二选一”计划；先复测这一次修改。"
