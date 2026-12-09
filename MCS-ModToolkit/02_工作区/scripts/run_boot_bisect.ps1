[CmdletBinding()]
param(
    [string]$WorkshopPath = "",

    [ValidateSet("", "restore")]
    [string]$Action = "",

    [string]$GameExe = "",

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
        try {
            $probe = & $name -c "import sys; sys.stdout.write(str(sys.version_info[0]))" 2>$null
            if ($probe -eq "3") {
                $script:PythonExe = $name
                return
            }
        } catch {
        }
    }
    throw "没有找到 Python 3。请安装 Python 3.9+（勾选 Add to PATH），或用 -Python 指定解释器路径。"
}

function Get-SteamLibraries {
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
        if ($null -eq $item) {
            continue
        }
        foreach ($propertyName in @("SteamPath", "InstallPath")) {
            $property = $item.PSObject.Properties[$propertyName]
            if ($null -ne $property -and -not [string]::IsNullOrWhiteSpace($property.Value)) {
                $steamRoots.Add($property.Value)
            }
        }
    }
    foreach ($extra in @(${env:ProgramFiles(x86)}, $env:ProgramFiles)) {
        if (-not [string]::IsNullOrWhiteSpace($extra)) {
            $steamRoots.Add((Join-Path $extra "Steam"))
        }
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
    foreach ($library in (Get-SteamLibraries)) {
        $candidate = Join-Path $library "steamapps\workshop\content\1189490"
        if (Test-Path -LiteralPath $candidate -PathType Container) {
            $candidates.Add($candidate)
        }
    }
    $unique = @($candidates | Sort-Object -Unique)
    if ($unique.Count -eq 1) {
        return $unique[0]
    }
    if ($unique.Count -gt 1) {
        Write-Host ""
        Write-Host "自动检测到 $($unique.Count) 个觅长生工坊目录：" -ForegroundColor Yellow
        for ($index = 0; $index -lt $unique.Count; $index++) {
            Write-Host ("  [{0}] {1}" -f ($index + 1), $unique[$index])
        }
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

function Resolve-GameExe {
    if (-not [string]::IsNullOrWhiteSpace($GameExe)) {
        $candidate = [System.IO.Path]::GetFullPath($GameExe)
        if (Test-Path -LiteralPath $candidate -PathType Leaf) {
            return $candidate
        }
        throw "GameExe 不存在: $candidate"
    }
    foreach ($library in (Get-SteamLibraries)) {
        foreach ($name in @("觅长生.exe", "MiChangSheng.exe")) {
            $candidate = Join-Path $library "steamapps\common\觅长生\$name"
            if (Test-Path -LiteralPath $candidate -PathType Leaf) {
                return $candidate
            }
        }
    }
    return ""
}

function Invoke-Tool {
    param([string[]]$ToolArgs)
    & $script:PythonExe @script:PythonPrefixArgs $toolScript @ToolArgs
    return $LASTEXITCODE
}

Initialize-Python
$toolScript = Join-Path $PSScriptRoot "boot_freeze_bisect.py"
if (-not (Test-Path -LiteralPath $toolScript -PathType Leaf)) {
    throw "找不到工具脚本: $toolScript"
}

try {
    $workshop = Resolve-WorkshopPath

    if ($Action -eq "restore") {
        Write-Host "正在还原全部被禁用的插件 DLL ..." -ForegroundColor Cyan
        Invoke-Tool @("enable", "--workshop-path", $workshop, "--all") | Out-Null
        Write-Host "还原完成。" -ForegroundColor Green
        exit 0
    }

    $gameExePath = Resolve-GameExe
    $done = $false
    while (-not $done) {
        Write-Host ""
        Write-Host "================ 觅长生 · 启动卡死排查 ================" -ForegroundColor Cyan
        Write-Host " 工坊目录: $workshop"
        if ([string]::IsNullOrWhiteSpace($gameExePath)) {
            Write-Host " 游戏程序: 未找到（自动测试不可用，将用人工验证模式）" -ForegroundColor Yellow
        } else {
            Write-Host " 游戏程序: $gameExePath"
        }
        Write-Host "------------------------------------------------------"
        Write-Host " [1] 一键禁用 3 个嫌疑插件（符仙拓展/万物编辑器/心境联动心情），再手动进游戏验证"
        Write-Host " [2] 自动二分定位（逐轮禁用一半插件；每轮请按提示启动游戏验证）"
        Write-Host " [3] 只对 3 个嫌疑插件二分（更快，先跑这个）"
        Write-Host " [4] 查看当前禁用状态 + 最近日志判定"
        Write-Host " [5] 全部还原（撤销本工具的全部禁用）"
        Write-Host " [0] 退出"
        Write-Host "======================================================"
        $choice = Read-Host "请选择"

        switch ($choice) {
            "1" {
                Write-Host "将禁用嫌疑插件（dry-run 预览）..." -ForegroundColor Cyan
                Invoke-Tool @("disable", "--workshop-path", $workshop, "--preset", "suspects") | Out-Null
                $confirm = Read-Host "确认执行请输 YES"
                if ($confirm -eq "YES") {
                    Invoke-Tool @("disable", "--workshop-path", $workshop, "--preset", "suspects", "--apply") | Out-Null
                    Write-Host ""
                    Write-Host "已禁用。现在请启动游戏：" -ForegroundColor Green
                    Write-Host "  · 能进入主界面 => 说明肇事插件就在这 3 个里；再选 [3] 精确定位"
                    Write-Host "  · 仍然卡死    => 选 [2] 对全部插件做二分"
                    Write-Host "  · 不管结果如何，收尾都可以选 [5] 全部还原"
                } else {
                    Write-Host "已取消。"
                }
            }
            "2" {
                if ([string]::IsNullOrWhiteSpace($gameExePath)) {
                    Write-Host "自动模式需要游戏程序；进入人工模式（每轮你自己启动游戏并回答）。" -ForegroundColor Yellow
                    Invoke-Tool @("bisect", "--workshop-path", $workshop, "--apply") | Out-Null
                } else {
                    $auto = Read-Host "用自动启动游戏模式？(y=自动 / 其他=人工)"
                    if ($auto -eq "y") {
                        Invoke-Tool @("bisect", "--workshop-path", $workshop, "--game-exe", $gameExePath, "--apply") | Out-Null
                    } else {
                        Invoke-Tool @("bisect", "--workshop-path", $workshop, "--apply") | Out-Null
                    }
                }
            }
            "3" {
                if ([string]::IsNullOrWhiteSpace($gameExePath)) {
                    Invoke-Tool @("bisect", "--workshop-path", $workshop, "--only-suspects", "--apply") | Out-Null
                } else {
                    $auto = Read-Host "用自动启动游戏模式？(y=自动 / 其他=人工)"
                    if ($auto -eq "y") {
                        Invoke-Tool @("bisect", "--workshop-path", $workshop, "--only-suspects", "--game-exe", $gameExePath, "--apply") | Out-Null
                    } else {
                        Invoke-Tool @("bisect", "--workshop-path", $workshop, "--only-suspects", "--apply") | Out-Null
                    }
                }
            }
            "4" {
                Invoke-Tool @("status", "--workshop-path", $workshop) | Out-Null
            }
            "5" {
                $confirm = Read-Host "确认全部还原请输 YES"
                if ($confirm -eq "YES") {
                    Invoke-Tool @("enable", "--workshop-path", $workshop, "--all") | Out-Null
                    Write-Host "已全部还原。" -ForegroundColor Green
                } else {
                    Write-Host "已取消。"
                }
            }
            "0" {
                $done = $true
            }
            default {
                Write-Host "无效选择。" -ForegroundColor Yellow
            }
        }
    }
} catch {
    Write-Host ""
    Write-Host "出错: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
