[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$GamePath,

    [Parameter(Mandatory = $true)]
    [string]$WorkshopPath,

    [string]$BepInExPath = "",

    [string]$OutputRoot = (Join-Path (Get-Location) "mcs-repair-evidence"),

    [string]$Python = "python"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

if (-not (Test-Path -LiteralPath $GamePath -PathType Container)) {
    throw "GamePath 不存在: $GamePath"
}
if (-not (Test-Path -LiteralPath $WorkshopPath -PathType Container)) {
    throw "WorkshopPath 不存在: $WorkshopPath"
}

if ([string]::IsNullOrWhiteSpace($BepInExPath)) {
    $candidate = Join-Path $WorkshopPath "2824349934\BepInEx"
    if (Test-Path -LiteralPath $candidate -PathType Container) {
        $BepInExPath = $candidate
    }
}

$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$runRoot = Join-Path $OutputRoot $stamp
New-Item -ItemType Directory -Path $runRoot -Force | Out-Null

$beforeDir = Join-Path $runRoot "mcs-diagnostics-before"
$beforeZip = $beforeDir + ".zip"
$evidenceZip = Join-Path $runRoot "mcs-first-batch-evidence.zip"

$collectArgs = @(
    (Join-Path $PSScriptRoot "collect_diagnostics.py"),
    "--game-path", $GamePath,
    "--workshop-path", $WorkshopPath,
    "--output", $beforeDir,
    "--zip"
)
if (-not [string]::IsNullOrWhiteSpace($BepInExPath)) {
    $collectArgs += @("--bepinex-path", $BepInExPath)
}

Write-Host "[1/2] 采集修复前诊断包（只读）..."
& $Python @collectArgs
if ($LASTEXITCODE -ne 0) {
    throw "collect_diagnostics.py 失败，退出码 $LASTEXITCODE"
}

$ids = @(
    "2989270221", "3018994631", "3022469099", "2830211617",
    "3033711351", "3582099627", "3091540214", "3482535732",
    "2830216834", "2920911522", "2934180563", "2950886963",
    "2959027287", "2959861130", "2974045833", "3828916331",
    "2968233692"
)

$packageArgs = @(
    (Join-Path $PSScriptRoot "package_mod_evidence.py"),
    "--workshop-path", $WorkshopPath,
    "--output", $evidenceZip,
    "--ids"
) + $ids

$logPath = ""
if (-not [string]::IsNullOrWhiteSpace($BepInExPath)) {
    $candidateLog = Join-Path $BepInExPath "LogOutput.log"
    if (Test-Path -LiteralPath $candidateLog -PathType Leaf) {
        $logPath = $candidateLog
        $packageArgs += @("--log", $logPath)
    }
}

Write-Host "[2/2] 打包首批 Mod 证据（只读）..."
& $Python @packageArgs
if ($LASTEXITCODE -ne 0) {
    throw "package_mod_evidence.py 失败，退出码 $LASTEXITCODE"
}

$sums = @()
foreach ($path in @($beforeZip, $evidenceZip)) {
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) {
        throw "预期产物不存在: $path"
    }
    $hash = Get-FileHash -LiteralPath $path -Algorithm SHA256
    $sums += "{0}  {1}" -f $hash.Hash.ToLowerInvariant(), (Split-Path -Leaf $path)
}
$sumPath = Join-Path $runRoot "SHA256SUMS.txt"
Set-Content -LiteralPath $sumPath -Value $sums -Encoding UTF8

Write-Host ""
Write-Host "完成。请上传以下两个 ZIP："
Write-Host "  1. $beforeZip"
Write-Host "  2. $evidenceZip"
Write-Host "校验文件: $sumPath"
Write-Host "本脚本只读取工坊与日志，不修改游戏或 Mod 文件。"
