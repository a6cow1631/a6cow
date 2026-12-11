# Pack sealed Exness M5 100k npz + wave runtime for Git LFS / cloud CTCRC.
# Run on Windows workspace C:\workspace\a6cow. ENABLE=false. Abort on sha mismatch.
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
if (-not (Test-Path (Join-Path $Root "lib\a6research"))) {
  $Root = "C:\workspace\a6cow"
}
Set-Location $Root

$BarsDir = Join-Path $Root "research\evidence\wave32_nonoil_2026_12_09\bars"
$PyCache = Join-Path $Root "lib\a6research\__pycache__"
$A6R = Join-Path $Root "lib\a6research"
$Stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$OutDir = Join-Path $Root ("research\evidence\sealed_cloud_pack_" + $Stamp)
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $OutDir "bars") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $OutDir "pycache") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $OutDir "py_sources") | Out-Null

$Sealed = @{
  "EURUSD_M5_6c37ad6319af.npz" = "d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12"
  "GBPUSD_M5_60a1e904aba4.npz" = "331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a"
  "XAUUSD_M5_d9213a8896ae.npz" = "81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea"
  "XAGUSD_M5_ca2670432792.npz" = "6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27"
}

function Get-Sha256([string]$Path) {
  return (Get-FileHash -Algorithm SHA256 -Path $Path).Hash.ToLowerInvariant()
}

$barReport = @()
foreach ($name in $Sealed.Keys) {
  $src = Join-Path $BarsDir $name
  if (-not (Test-Path $src)) { throw "MISSING sealed npz: $src" }
  $got = Get-Sha256 $src
  $want = $Sealed[$name]
  if ($got -ne $want) { throw "SHA MISMATCH $name`n want=$want`n got=$got" }
  Copy-Item $src (Join-Path $OutDir "bars\$name")
  $meta = $src -replace '\.npz$', '.meta.json'
  if (Test-Path $meta) { Copy-Item $meta (Join-Path $OutDir "bars\") }
  $barReport += [pscustomobject]@{ file = $name; sha256 = $got; ok = $true }
  Write-Host "OK bar $name"
}

$LoadOrder = @(
  "mt5_bars_v1","cost_screen_v1","wave1_registry","wave2_coarse_bt_v1","wave3_iterate_v1",
  "wave4_robust_v1","wave5_revise_v1","wave6_wf_v1","wave7_wf_v1","wave8_wf_v1","wave9_wf_v1",
  "wave10_wf_v1","wave11_wf_v1","wave12_wf_v1","wave13_wf_v1","wave14_combo_v1",
  "wave15_limit_grid_v1","wave16_champ_combo_v1","wave17_wf_v1","wave18_4line_combo_v1",
  "wave19_wf_v1","wave20_5line_combo_v1","wave21_limit_grid_v1",
  "wave23_er_push_v1","wave33_is_stable_v1","wave34_family_strats_v1","_wave23_bootstrap"
)

$modReport = @()
foreach ($name in $LoadOrder) {
  $py = Join-Path $A6R ($name + ".py")
  $pyScripts = Join-Path $A6R ("scripts\" + $name + ".py")
  $found = $false
  if (Test-Path $py) {
    Copy-Item $py (Join-Path $OutDir "py_sources\$name.py")
    $modReport += [pscustomobject]@{ module = $name; kind = "py"; path = $py; sha256 = (Get-Sha256 $py) }
    $found = $true
  } elseif (Test-Path $pyScripts) {
    Copy-Item $pyScripts (Join-Path $OutDir "py_sources\$name.py")
    $modReport += [pscustomobject]@{ module = $name; kind = "py_scripts"; path = $pyScripts; sha256 = (Get-Sha256 $pyScripts) }
    $found = $true
  }
  $pycs = @()
  if (Test-Path $PyCache) {
    $pycs = Get-ChildItem -Path $PyCache -Filter ($name + ".cpython-*.pyc") -ErrorAction SilentlyContinue
  }
  foreach ($p in $pycs) {
    Copy-Item $p.FullName (Join-Path $OutDir "pycache\$($p.Name)")
    $modReport += [pscustomobject]@{ module = $name; kind = "pyc"; path = $p.FullName; sha256 = (Get-Sha256 $p.FullName) }
    $found = $true
  }
  if (-not $found) { throw "MISSING module source/pyc: $name" }
  Write-Host "OK mod $name"
}

$Cost = Join-Path $Root "lib\a6cost\exness_cost_params_v1.json"
if (Test-Path $Cost) {
  New-Item -ItemType Directory -Force -Path (Join-Path $OutDir "a6cost") | Out-Null
  Copy-Item $Cost (Join-Path $OutDir "a6cost\")
}

$Manifest = [ordered]@{
  kind = "sealed_cloud_pack"
  ENABLE = $false
  AllowSend = $false
  created_hk = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
  workspace = $Root
  bars = $barReport
  modules = $modReport
  install_hint = @(
    "Copy bars\* -> research/evidence/wave32_nonoil_2026_12_09/bars/",
    "Copy py_sources\*.py -> lib/a6research/ (and scripts/_wave23_bootstrap.py if present)",
    "Copy pycache\* -> lib/a6research/__pycache__/",
    "PYTHONPATH=lib python lib/a6research/scripts/run_close_to_close_return_crosscorr_htf_v1.py"
  )
  forbid = @("public_feed_substitute","refetch_different_window","sha_mismatch","gate_relax")
}
$ManifestPath = Join-Path $OutDir "MANIFEST.json"
($Manifest | ConvertTo-Json -Depth 6) | Set-Content -Encoding UTF8 $ManifestPath

$Tgz = Join-Path $OutDir "sealed_cloud_pack.tgz"
if (Get-Command tar -ErrorAction SilentlyContinue) {
  tar -czf $Tgz -C $OutDir bars pycache py_sources a6cost MANIFEST.json 2>$null
  if (Test-Path $Tgz) { Write-Host "Wrote $Tgz" }
}

Write-Host ""
Write-Host "PACK OK: $OutDir"
Write-Host "Next: .gitattributes already tracks sealed_cloud_pack_* (LFS); commit pack (see docs/sealed-bar-lfs-pack-checklist-2026-12-11.md)"
Write-Host "Then: agent worker start + scripts\local_return_ctcrc_queue.ps1"
Write-Host "Doc: docs\local-return-ctcrc-unblock-runbook-2026-12-11.md"
