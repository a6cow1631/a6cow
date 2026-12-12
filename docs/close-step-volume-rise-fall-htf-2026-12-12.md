# close-step-volume-rise-fall-htf — Track 1 CSVRF

整理時間：2026-12-12 12:35（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/close-step-volume-rise-fall-htf-3a4a` · PR #1095  
Tip SHA：`67c295756b439eea320704cafc4a590308c6f1bd`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud 0/24 is not the seal. This note records the local reseal.

## 上游
- #1091 CSRRS：ZERO_FAMILY_EXHAUSTED 0／24；sealed `b7a5e4dae80fd744555a2af0aab2e419c341cde0`
- Git base and merge-base equal that seal.
- GitHub stack did not attach. That is allowed because the merge-base is the #1091 seal.
- #1094, #1093, #1088, #1082, #1074, and #1071 are not ancestors.
- #1094 stays open and unsealed.

## 機制
- Live series：sign(window close displacement) × fraction of consecutive look-window pairs where tick volume rises and the absolute close-to-close step falls
- Floor CSVRF_FLOOR = 0.18
- Modes：CsvrfFail／CsvrfClear／CsvrfBoth
- Implemented in `compute_csvrf_z_level`. Strategy calls that function.
- Not #1079 peak lag, not shrink share alone, not a full sign-disagreement share that also counts fall/rise, and not rank gap.
- Geometry assert：GEOM_OK
- Wave32 bar caches present for EURUSD, GBPUSD, XAUUSD, XAGUSD

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 開滿 24 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_CSVRFHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘日率代理 | ≈**0.0762%/日**（XAUUSD H4 CsvrfBoth，n_is=76，e_is=+0.0967，e_oos=+0.6861；n_is<100 未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

Prescreen hits were XAUUSD H1 CsvrfFail and CsvrfBoth. Those cells later failed the admission book. No cell passed.

## Evidence
`research/evidence/thick_edge_close_step_volume_rise_fall_htf_2026_12_12/`  
local run log：`research/evidence/_csvrf_seal_run.log`  
cloud screen log retained：`research/evidence/_csvrf_prescreen_run.log`
