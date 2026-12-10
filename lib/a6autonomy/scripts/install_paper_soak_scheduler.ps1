#Requires -Version 5.1
<#
.SYNOPSIS
  Register 24h paper-soak Task Scheduler jobs (EA dry-run monitor + autonomy health).

.DESCRIPTION
  Creates/updates:
    - A6PaperSoakTick     every 15 minutes  (dry-run ledger + health + red lines)
    - A6AutonomyHealth    every 15 minutes  (reuse autonomy health)
    - A6AutonomyWatchdog  every 10 minutes  (ALERT only; never ENABLE)

  HARD RED LINES: ENABLE=false · AllowSend=false · no OrderSend · no open live fills.
  This script never flips ENABLE / AllowSend / ADAPT_ENABLE.

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File C:\workspace\a6cow\lib\a6autonomy\scripts\install_paper_soak_scheduler.ps1 -WhatIfOnly
  powershell -ExecutionPolicy Bypass -File ...\install_paper_soak_scheduler.ps1
  powershell -ExecutionPolicy Bypass -File ...\install_paper_soak_scheduler.ps1 -Unregister
#>

[CmdletBinding()]
param(
  [switch]$Unregister,
  [switch]$WhatIfOnly,
  [int]$TickMinutes = 15,
  # Finite duration required by Task Scheduler (MaxValue XML is rejected).
  # Default 25h covers a 24h paper soak with a small buffer.
  [int]$DurationHours = 25,
  # Optional hard start (local clock). Empty = ~1 minute from now.
  [string]$StartAtLocal = ''
)

$ErrorActionPreference = 'Stop'
$pyCmd = Get-Command python -ErrorAction SilentlyContinue
$Python = if ($pyCmd) { $pyCmd.Source } else { 'python' }

$Root = 'C:\workspace\a6cow\lib\a6autonomy\scripts'
$WorkDir = 'C:\workspace\a6cow'

$Tasks = @(
  @{ Name = 'A6PaperSoakTick';    Script = 'run_paper_soak_tick_v1.py';     Args = '';       Minutes = $TickMinutes },
  @{ Name = 'A6AutonomyHealth';   Script = 'run_autonomy_health_v1.py';     Args = '';       Minutes = 15 },
  @{ Name = 'A6AutonomyWatchdog'; Script = 'run_autonomy_watchdog_v1.py';   Args = '--alert'; Minutes = 10 }
)

Write-Host 'A6 Paper Soak scheduler — ENABLE=false / AllowSend=false / no OrderSend / no open positions'

foreach ($t in $Tasks) {
  $taskName = $t.Name
  if ($Unregister) {
    if (Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue) {
      if ($WhatIfOnly) { Write-Host "WHATIF unregister $taskName"; continue }
      Unregister-ScheduledTask -TaskName $taskName -Confirm:$false
      Write-Host "Unregistered $taskName"
    } else {
      Write-Host "Skip (missing) $taskName"
    }
    continue
  }

  $pyArgs = "`"$Root\$($t.Script)`""
  if ($t.Args) { $pyArgs = "$pyArgs $($t.Args)" }
  $action = New-ScheduledTaskAction -Execute $Python -Argument $pyArgs -WorkingDirectory $WorkDir
  if ($StartAtLocal) {
    $startAt = [datetime]::Parse($StartAtLocal)
  } else {
    $startAt = (Get-Date).AddMinutes(1)
  }
  $repDuration = New-TimeSpan -Hours ([Math]::Max(1, $DurationHours))
  $trigger = New-ScheduledTaskTrigger -Once -At $startAt -RepetitionInterval (New-TimeSpan -Minutes $t.Minutes) -RepetitionDuration $repDuration
  # Stop when the 25h repetition window ends (matches prior StopAtDurationEnd=true).
  $trigger.Repetition.StopAtDurationEnd = $true
  $settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
  $principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited

  if ($WhatIfOnly) {
    Write-Host "WHATIF register $taskName -> $Python $pyArgs (every $($t.Minutes)m for ${DurationHours}h from $startAt)"
    continue
  }

  Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Force | Out-Null
  Write-Host "Registered $taskName (every $($t.Minutes)m; start=$startAt; duration=${DurationHours}h; StopAtDurationEnd=true)"
}

Write-Host 'Done. Tasks observe paper dry-run only — they never ENABLE trading or send orders.'
