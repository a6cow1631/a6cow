#Requires -Version 5.1
<#
.SYNOPSIS
  Rebuild lib\a6demo\state from research\evidence\g_demo_2026_12_09.

.DESCRIPTION
  Restores session / status / ledger live files without rewriting clock_start.
  Never flips ENABLE / AllowSend. Use when state/ is missing but evidence remains.

.PARAMETER WhatIfOnly
  Print planned copies without writing.
#>
[CmdletBinding()]
param(
    [switch]$WhatIfOnly
)

$ErrorActionPreference = "Stop"

$Workspace = "C:\workspace\a6cow"
$Evidence = Join-Path $Workspace "research\evidence\g_demo_2026_12_09"
$State = Join-Path $Workspace "lib\a6demo\state"

$map = @(
    @{ Src = "session.json"; Dst = "g_demo_session.json" },
    @{ Src = "status_last.json"; Dst = "g_demo_status.json" },
    @{ Src = "ledger_last.json"; Dst = "g_demo_ledger.json" }
)

foreach ($m in $map) {
    $from = Join-Path $Evidence $m.Src
    if (-not (Test-Path -LiteralPath $from)) {
        throw "Missing evidence file: $from"
    }
}

if ($WhatIfOnly) {
    Write-Host "WhatIf: would create $State"
    foreach ($m in $map) {
        Write-Host ("WhatIf: {0} -> {1}" -f (Join-Path $Evidence $m.Src), (Join-Path $State $m.Dst))
    }
    exit 0
}

New-Item -ItemType Directory -Force -Path $State | Out-Null
foreach ($m in $map) {
    Copy-Item -LiteralPath (Join-Path $Evidence $m.Src) -Destination (Join-Path $State $m.Dst) -Force
}

$session = Get-Content (Join-Path $State "g_demo_session.json") -Raw | ConvertFrom-Json
Write-Host "Rehydrated state under $State"
Write-Host ("clock_start={0} planned_end={1} ENABLE={2}" -f `
    $session.clock_start_ts_hk, $session.planned_end_ts_hk, $session.ENABLE)
