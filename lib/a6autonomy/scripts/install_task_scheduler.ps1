#Requires -Version 5.1
<#
.SYNOPSIS
  Register A6 autonomy skeleton tasks in Windows Task Scheduler (monitor-only).

.DESCRIPTION
  Creates (or updates) three scheduled tasks:
    - A6AutonomyHealth   every 15 minutes
    - A6AutonomyDrift    every 30 minutes
    - A6AutonomyEOD      daily 23:55 Asia/Hong_Kong-ish (local clock)
    - A6AutonomyWatchdog every 10 minutes

  HARD RED LINES: ENABLE=false · AllowSend=false · no OrderSend · no auto-ENABLE.
  This script never flips ENABLE. Review as Administrator if task creation fails.

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File C:\workspace\a6cow\lib\a6autonomy\scripts\install_task_scheduler.ps1
  powershell -ExecutionPolicy Bypass -File ...\install_task_scheduler.ps1 -Unregister
#>

[CmdletBinding()]
param(
  [switch]$Unregister,
  [switch]$WhatIfOnly
)

$ErrorActionPreference = 'Stop'
$pyCmd = Get-Command python -ErrorAction SilentlyContinue
$Python = if ($pyCmd) { $pyCmd.Source } else { 'python' }

$Root = 'C:\workspace\a6cow\lib\a6autonomy\scripts'
$Tasks = @(
  @{ Name = 'A6AutonomyWatchdog'; Script = 'run_autonomy_watchdog_v1.py'; Args = '--alert';   Minutes = 10; Daily = $false },
  @{ Name = 'A6AutonomyHealth';    Script = 'run_autonomy_health_v1.py';    Args = '';         Minutes = 15; Daily = $false },
  @{ Name = 'A6AutonomyDrift';     Script = 'run_autonomy_drift_v1.py';     Args = '';         Minutes = 30; Daily = $false },
  @{ Name = 'A6AutonomyEOD';       Script = 'run_autonomy_eod_v1.py';       Args = '--write-events'; Minutes = 0; Daily = $true; At = '23:55' }
)

Write-Host 'A6 Autonomy Task Scheduler helper — ENABLE=false / AllowSend=false / no auto-ENABLE'

foreach ($t in $Tasks) {
  $taskName = $t.Name
  if ($Unregister) {
    if (Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue) {
      if ($WhatIfOnly) { Write-Host "WHATIF unregister $taskName"; continue }
      Unregister-ScheduledTask -TaskName $taskName -Confirm:$false
      Write-Host "Unregistered $taskName"
    }
    continue
  }

  $pyArgs = "`"$Root\$($t.Script)`""
  if ($t.Args) { $pyArgs = "$pyArgs $($t.Args)" }
  $action = New-ScheduledTaskAction -Execute $Python -Argument $pyArgs -WorkingDirectory 'C:\workspace\a6cow'

  if ($t.Daily) {
    $trigger = New-ScheduledTaskTrigger -Daily -At $t.At
  } else {
    # Task Scheduler rejects TimeSpan.MaxValue XML; use 30-day rolling window.
    $trigger = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes $t.Minutes) -RepetitionDuration (New-TimeSpan -Days 30)
  }

  $settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
  $principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited

  if ($WhatIfOnly) {
    Write-Host "WHATIF register $taskName -> $Python $pyArgs"
    continue
  }

  Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Force | Out-Null
  Write-Host "Registered $taskName"
}

Write-Host 'Done. Tasks observe only — they never ENABLE trading.'
