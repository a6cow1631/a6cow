# Wave24 E_R push evidence (AC-117)

**RESEARCH_ONLY.** `ENABLE=false`. Production Portfolio MDD **8%** unchanged.

## Status

**NO_LARGER_LEVER_VS_WAVE23** — `success_claim=false`.

| Pack | P(≥100k) | p50 |
|---|---:|---:|
| AC-115 baseline (5-line) | ≈13.9% | ≈20.6k |
| Wave23 +USOIL equal 1/6 | ≈17.0% | ≈21.2k |
| Wave24 best risk5 scheme (USOIL TS96 1/6) | ≈16.4% | ≈20.6k |

Line-level note: `USOIL-UKFIX-BOTH-N12-LONG-NYSHORT-K0-TS96-RR2p5` OOS E_R≈**0.195** vs Wave23≈0.105 (IS/OOS both >0).  
Folding into risk5% pack does **not** lift P/p50 (hard-stop saturation). New markets **0** passers. Median ≪100k.

## Files

| File | Role |
|---|---|
| `wave24_edge_handoff.json` | Local real WF (passers + fails) |
| `wave24_second_pass_near_miss.json` | UKOIL/EURCHF discrete near-miss FAIL |
| `wave24_er_push_calibration.json` | Schemes + MC fold-in |
| `wave24_er_push_summary.json` | Headline |
| `wave24_er_push_index.json` | Pointers + sha |
| `lines/*_evidence.json` | Per-cell coarse WF |
| `bars/*.npz` | Local MT5 caches (may be untracked) |

## Replay

```powershell
$env:PYTHONPATH = "C:\workspace\a6cow\lib"
python C:\workspace\a6cow\lib\a6research\scripts\run_wave24_local_edge_wf_v1.py
python C:\workspace\a6cow\lib\a6research\scripts\run_wave24_second_pass_near_miss_v1.py
python C:\workspace\a6cow\lib\a6research\scripts\run_wave24_er_push_v1.py
```
