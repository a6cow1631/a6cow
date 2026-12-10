#Requires -Version 5.1
<#
.SYNOPSIS
  Install / uninstall G-DEMO ledger tick Task Scheduler job.

.DESCRIPTION
  Registers A6GDemoLedgerTick: every 30 minutes for ~14d+buffer.
  Never flips Portfolio ENABLE / AllowSend.
  Does not rewrite session clock_start.

.PARAMETER WhatIfOnly
  Print the planned action without registering.

.PARAMETER Unregister
  Remove the scheduled task if present.
#>
[CmdletBinding()]
param(
    [switch]$WhatIfOnly,
    [switch]$Unregister
)

$ErrorActionPreference = "Stop"

$TaskName = "A6GDemoLedgerTick"
$Workspace = "C:\workspace\a6cow"
$PyCmd = Get-Command python -ErrorAction SilentlyContinue
if ($PyCmd) {
    $Python = $PyCmd.Source
} else {
    $Python = "python"
}
$TickScript = Join-Path $Workspace "lib\a6demo\scripts\run_g_demo_tick_v1.py"
# 14 days + ~1 day buffer at 30-min cadence ≈ 337 hours
$Duration = New-TimeSpan -Hours 337
$Interval = New-TimeSpan -Minutes 30

if ($Unregister) {
    if ($WhatIfOnly) {
        Write-Host "WhatIf: would unregister task $TaskName"
        exit 0
    }
    if (Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue) {
        Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
        Write-Host "Unregistered $TaskName"
    } else {
        Write-Host "Task $TaskName not found"
    }
    exit 0
}

if (-not (Test-Path -LiteralPath $TickScript)) {
    throw "Tick script missing: $TickScript"
}

$Arg = "`"$TickScript`""
$Action = New-ScheduledTaskAction -Execute $Python -Argument $Arg -WorkingDirectory $Workspace
$Trigger = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) `
    -RepetitionInterval $Interval -RepetitionDuration $Duration
$Settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -MultipleInstances IgnoreNew

$Desc = "G-DEMO ledger tick every 30m (~14d+buffer). Never ENABLE/AllowSend. Never rewrite clock_start."

if ($WhatIfOnly) {
    Write-Host "WhatIf: would register $TaskName"
    Write-Host "  Execute : $Python $Arg"
    Write-Host "  WorkDir : $Workspace"
    Write-Host "  Interval: $($Interval.TotalMinutes) min"
    Write-Host "  Duration: $($Duration.TotalHours) h"
    Write-Host "  Desc    : $Desc"
    exit 0
}

Register-ScheduledTask `
    -TaskName $TaskName `
    -Action $Action `
    -Trigger $Trigger `
    -Settings $Settings `
    -Description $Desc `
    -Force | Out-Null

$t = Get-ScheduledTask -TaskName $TaskName
Write-Host "Registered $TaskName state=$($t.State)"
Write-Host "ENABLE/AllowSend remain false (hardcoded in a6demo)."
