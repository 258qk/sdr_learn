<#
.SYNOPSIS
    在 verilog\<节点>\sim\ 下运行 xsim 仿真；源码目录保持干净。

.DESCRIPTION
    节点用 -Node N0.1 或 -Path <节点里的文件> 指定（给 VS Code 任务用）；
    顶层 -Top 不填时自动取该节点下第一个 *_tb.v 的文件名。

.EXAMPLE
    .\run_xsim.ps1 -Node N0.1 -Top divider_tb
    .\run_xsim.ps1 -Path E:\AI_ramo\Fpga_learn\sdr_receiver\verilog\N0.1\divider_tb.v
    .\run_xsim.ps1 -Path E:\AI_ramo\Fpga_learn\sdr_receiver\verilog\N0.1\divider_tb.v -Gui
#>
param(
    [string]$Node,
    [string]$Path,
    [string]$Top,
    [switch]$Gui
)

$ErrorActionPreference = 'Stop'

$verilogRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path

function Resolve-NodeDirectory {
    param([string]$VerilogRoot, [string]$NodeName, [string]$AnyPath)

    if ($NodeName) {
        $d = Join-Path $VerilogRoot $NodeName
        if (Test-Path -LiteralPath $d) { return (Resolve-Path -LiteralPath $d).Path }
        throw "节点目录不存在: $d"
    }
    if (-not $AnyPath) { throw "请用 -Node N0.1 或 -Path <节点里的文件> 指定节点" }

    if (Test-Path -LiteralPath $AnyPath -PathType Leaf) {
        $cur = Split-Path -Parent (Resolve-Path -LiteralPath $AnyPath).Path
    } else {
        $cur = (Resolve-Path -LiteralPath $AnyPath).Path
    }

    while ($cur) {
        if ($cur.StartsWith($VerilogRoot, [System.StringComparison]::OrdinalIgnoreCase)) {
            $hasV = Get-ChildItem -LiteralPath $cur -Filter '*.v' -File -ErrorAction SilentlyContinue | Select-Object -First 1
            if ($hasV) { return $cur }
        } else {
            throw "给的路径不在 verilog 目录下: $AnyPath"
        }
        $parent = Split-Path -Parent $cur
        if (-not $parent -or $parent -eq $cur) { break }
        $cur = $parent
    }
    throw "从路径里找不到包含 .v 的节点目录: $AnyPath"
}

$nodeDir = Resolve-NodeDirectory -VerilogRoot $verilogRoot -NodeName $Node -AnyPath $Path
$nodeName = Split-Path -Leaf $nodeDir

$simDir = Join-Path $nodeDir 'sim'
New-Item -ItemType Directory -Force -Path $simDir | Out-Null

# ---- 顶层：没给就自动找第一个 *_tb.v ----
if (-not $Top) {
    $tb = Get-ChildItem -LiteralPath $nodeDir -Filter '*_tb.v' -File | Sort-Object Name | Select-Object -First 1
    if (-not $tb) { throw "没给 -Top，且 $nodeDir 下没有 *_tb.v 可以自动识别" }
    $Top = [System.IO.Path]::GetFileNameWithoutExtension($tb.Name)
}

$src = Get-ChildItem -LiteralPath $nodeDir -Filter '*.v' -File |
       Sort-Object Name |
       ForEach-Object { '"' + $_.FullName + '"' }
if (-not $src) { throw "在 $nodeDir 下没有找到 .v 文件" }

$settings = 'E:\Vivado2\2026.1\Vivado\settings64.bat'
if (-not (Test-Path -LiteralPath $settings)) { throw "找不到 Vivado settings64.bat: $settings" }

$cmd = 'call "' + $settings + '" >nul 2>&1'
$cmd += ' && cd /d "' + $simDir + '"'
$cmd += ' && xvlog ' + ($src -join ' ')
$cmd += ' && xelab -debug typical ' + $Top + ' -s sim'
$cmd += ' && xsim sim -runall'
if ($Gui) { $cmd += ' -gui' }

Write-Host ('节点    : ' + $nodeName)
Write-Host ('顶层    : ' + $Top)
Write-Host ('源码目录: ' + $nodeDir)
Write-Host ('仿真目录: ' + $simDir)
cmd /c $cmd
