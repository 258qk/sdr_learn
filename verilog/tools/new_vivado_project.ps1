<#
.SYNOPSIS
    为指定节点创建 / 重建 / 打开 Vivado 工程。

.DESCRIPTION
    - 节点可以用 -Node N0.1 指定，也可以用 -Path <节点里的文件> 自动推断（给 VS Code 任务用）
    - 自动收集 verilog\<节点>\ 下的 .v 文件：
        * 非 *_tb.v  → sources_1（设计源）
        * *_tb.v     → sim_1（仿真源）
    - 顶层自动推断：设计顶层 = 第一个 RTL 文件名；仿真顶层 = 第一个 *_tb 文件名
    - 工程生成在 verilog\<节点>\vivado\<节点>.xpr
    - 已存在时不会重建，除非加 -Force

.EXAMPLE
    .\new_vivado_project.ps1 -Node N0.1 -Open
    .\new_vivado_project.ps1 -Path E:\AI_ramo\Fpga_learn\sdr_receiver\verilog\N0.1\divider.v -Open
    .\new_vivado_project.ps1 -Node N0.1 -Force -Open
#>
param(
    [string]$Node,
    [string]$Path,
    [string]$Part = 'xc7a35tfgg484-2',
    [switch]$Force,
    [switch]$Open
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

$projDir = Join-Path $nodeDir 'vivado'
$projFile = Join-Path $projDir "$nodeName.xpr"

if ((Test-Path -LiteralPath $projFile) -and -not $Force) {
    Write-Host "工程已存在: $projFile"
    Write-Host "如需重建请加 -Force"
    if ($Open) { Start-Process -FilePath $projFile }
    return
}

# ---- 收集源文件 ----
$vFiles = Get-ChildItem -LiteralPath $nodeDir -Filter '*.v' -File | Sort-Object Name
if (-not $vFiles) { throw "在 $nodeDir 下没有找到 .v 文件" }

$rtlFiles = @($vFiles | Where-Object { $_.Name -notmatch '_tb\.v$' })
$tbFiles = @($vFiles | Where-Object { $_.Name -match '_tb\.v$' })
if ($rtlFiles.Count -eq 0) { throw "没有找到 RTL 文件（除 *_tb.v 以外的 .v）" }

$srcTop = [System.IO.Path]::GetFileNameWithoutExtension($rtlFiles[0].Name)
$simTop = if ($tbFiles.Count -gt 0) { [System.IO.Path]::GetFileNameWithoutExtension($tbFiles[0].Name) } else { $srcTop }

# ---- 清掉旧工程（Force 时）----
if ($Force -and (Test-Path -LiteralPath $projDir)) {
    Remove-Item -LiteralPath $projDir -Recurse -Force
}

# ---- 生成 Tcl ----
$settings = 'E:\Vivado2\2026.1\Vivado\settings64.bat'
if (-not (Test-Path -LiteralPath $settings)) { throw "找不到 Vivado settings64.bat: $settings" }

$toFwd = { param($p) $p.Replace('\', '/') }
$projDirFwd = & $toFwd $projDir
$tcl = New-Object System.Text.StringBuilder
[void]$tcl.AppendLine("set n {$nodeName}")
[void]$tcl.AppendLine("create_project `$n {$projDirFwd} -part $Part -force")
foreach ($f in $rtlFiles) {
    [void]$tcl.AppendLine('add_files -norecurse -fileset sources_1 {' + (& $toFwd $f.FullName) + '}')
}
foreach ($f in $tbFiles) {
    [void]$tcl.AppendLine('add_files -norecurse -fileset sim_1 {' + (& $toFwd $f.FullName) + '}')
}
[void]$tcl.AppendLine("set_property top $srcTop [get_filesets sources_1]")
[void]$tcl.AppendLine("set_property top $simTop [get_filesets sim_1]")
[void]$tcl.AppendLine("update_compile_order -fileset sources_1")
[void]$tcl.AppendLine("update_compile_order -fileset sim_1")
[void]$tcl.AppendLine('puts "=== PROJECT READY ==="')
[void]$tcl.AppendLine('close_project')
[void]$tcl.AppendLine('exit')

$tmp = Join-Path $env:TEMP "vivado_new_project_$nodeName"
New-Item -ItemType Directory -Force $tmp | Out-Null
$tclPath = Join-Path $tmp 'create.tcl'
[System.IO.File]::WriteAllText($tclPath, $tcl.ToString(), (New-Object System.Text.UTF8Encoding($false)))

# ---- 调用 Vivado batch ----
Write-Host ("节点      : " + $nodeName)
Write-Host ("工程位置  : " + $projDir)
Write-Host ("器件      : " + $Part)
Write-Host ("设计顶层  : " + $srcTop)
Write-Host ("仿真顶层  : " + $simTop)
Write-Host ("RTL 文件  : " + (($rtlFiles | ForEach-Object { $_.Name }) -join ', '))
Write-Host ("TB 文件   : " + (($tbFiles | ForEach-Object { $_.Name }) -join ', '))

$cmd = 'call "' + $settings + '" >nul 2>&1 && cd /d "' + $tmp + '" && vivado -mode batch -source "' + $tclPath + '" -nolog -nojournal'
$out = cmd /c $cmd 2>&1
$ok = ($out | Select-String -Pattern 'PROJECT READY').Count -gt 0
$err = $out | Select-String -Pattern '^ERROR:' | Select-Object -First 5

if ($ok) {
    Write-Host "`n[OK] 工程创建成功: $projFile" -ForegroundColor Green
} else {
    Write-Host "`n[FAIL] 工程创建失败：" -ForegroundColor Red
    $err | ForEach-Object { Write-Host ("  " + $_.Line) }
    exit 1
}

if ($Open) {
    Write-Host "正在打开 Vivado 工程..."
    Start-Process -FilePath $projFile
}
