# Wave23 E_R push evidence (AC-116)

**RESEARCH_ONLY.** `ENABLE=false`. Production Portfolio MDD **8%** unchanged.

## Status

**SUCCESS_LEVER_PROVEN** (local DESKTOP-PKSLKH3) — sixth-line **USOIL** passer folded into 40% pack MC.

| Pack | P(≥100k) | p50 |
|---|---:|---:|
| AC-115 baseline (5-line) | ≈13.9% | ≈20.6k |
| +USOIL equal-weight 1/6 | ≈17.0% | ≈21.2k |

Passer: `USOIL-UKFIX-BOTH-N12-LONG-NYSHORT-K0-TS72-RR2p5` — IS 145／E_R +0.030；OOS E_R +0.105 @ cost×1.5.  
Median ≪100k. Expectation ≠ guarantee. Coarse WF ≠ sealed OOS.

## Files

| File | Role |
|---|---|
| `wave23_sixth_line_handoff.json` | Local real WF handoff (passers + fails) |
| `wave23_er_push_calibration.json` | Geometry + MC + handoff fold-in |
| `wave23_er_push_summary.json` | Headline |
| `wave23_er_push_index.json` | Pointers + sha |
| `lines/*_evidence.json` | Per-cell coarse WF |
| `bars/*.npz` | Local MT5 caches (re-fetchable; may be untracked) |

## Replay

```powershell
$env:PYTHONPATH = "C:\workspace\a6cow\lib"
python C:\workspace\a6cow\lib\a6research\scripts\run_wave23_local_sixth_line_wf_v1.py
python C:\workspace\a6cow\lib\a6research\scripts\run_wave23_er_push_v1.py
```
