# Local-return CTCRC→… sealed unblock queue (Windows C:\workspace\a6cow).
# ENABLE=false. Never relax gates. Never fake 24-cell. Stop on gate fail.
# Usage:
#   powershell -ExecutionPolicy Bypass -File .\scripts\local_return_ctcrc_queue.ps1
#   powershell -ExecutionPolicy Bypass -File .\scripts\local_return_ctcrc_queue.ps1 -PreflightOnly
param(
  [switch]$PreflightOnly,
  [switch]$SkipWorkerHint
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
if (-not (Test-Path (Join-Path $Root "lib\a6research"))) {
  $Root = "C:\workspace\a6cow"
}
Set-Location $Root

$env:PYTHONPATH = Join-Path $Root "lib"
$env:A6COW_ENABLE = "false"
$env:A6COW_ALLOW_SEND = "false"

Write-Host "=== a6cow local-return CTCRC queue ==="
Write-Host "workspace: $Root"
Write-Host "ENABLE=false  AllowSend=false  cloud_ops_day_rate_headroom=0"
Write-Host ""

if (-not $SkipWorkerHint) {
  Write-Host "Hint: if self-hosted is offline, run: agent worker start"
  Write-Host ""
}

$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { $py = Get-Command python3 -ErrorAction SilentlyContinue }
if (-not $py) { throw "python not found on PATH" }

$argsList = @("lib\a6research\scripts\run_local_return_ctcrc_queue_v1.py")
if ($PreflightOnly) { $argsList += "--preflight-only" }

& $py.Source @argsList
$exit = $LASTEXITCODE
Write-Host ""
Write-Host "Evidence: research\evidence\local_return_ctcrc_unblock_2026_12_11\"
Write-Host "Doc: docs\local-return-ctcrc-unblock-runbook-2026-12-11.md"
exit $exit
