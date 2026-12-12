# tick-volume-change-size-rank-htf — Track 1 TVCSR

整理時間：2026-12-12 12:52（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-change-size-rank-htf-3a4a` · PR #1103  
Tip SHA：`d6080c66d2cb20f95f6da668f56fc93b29c461ec`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud ZERO_FAMILY_EXHAUSTED 0/24 is not the seal. This note records the local reseal.

## 上游
- #1101 TVCSP：PRESCREEN_FAIL 0／6；sealed `a624770c912f1e457c9d14e8b5e1add0add76298`
- Git base and merge-base equal that seal.
- GitHub stack object base is the #1095 seal. The required git check is the #1101 seal.
- #1096 and #1094 are not ancestors.
- #1096 and #1094 stay open and unsealed.
- #1101 stays sealed.

## 機制
- Live series：sign(window close displacement) × percentile rank of the latest absolute tick-volume change among the look-window absolute tick-volume changes
- Floor TVCSR_FLOOR = 0.52
- Modes：TvcsrFail／TvcsrClear／TvcsrBoth
- Implemented in `compute_tvcsr_z_level`. Strategy calls that function.
- Not volume-level rank, not close-step size rank, not a rank gap between volume change and absolute close-step change, and not volume-change sign persist.
- Geometry assert：GEOM_OK
- Wave32 bar caches present for EURUSD, GBPUSD, XAUUSD, XAGUSD

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 開滿 24 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_TVCSRHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘日率代理 | ≈**0.0402%/日**（GBPUSD H4 TvcsrFail，n_is=101，e_is=−0.2257，e_oos=+0.1312；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

Prescreen hits：XAUUSD H1 TvcsrFail n_is=84 e_is=+0.0673 and XAUUSD H1 TvcsrBoth n_is=86 e_is=+0.1477. XAUUSD H1 TvcsrClear n_is=21 e_is=+0.3758 missed the sample gate.

## Cloud vs local
- Cloud：ZERO_FAMILY_EXHAUSTED 0／24. Not a seal.
- Local：ZERO_FAMILY_EXHAUSTED 0／24. This is the seal.

## Evidence
`research/evidence/thick_edge_tick_volume_change_size_rank_htf_2026_12_12/`  
local run log：`research/evidence/_tvcsr_seal_run.log`  
cloud screen log retained：`research/evidence/_tvcsr_prescreen_run.log`
