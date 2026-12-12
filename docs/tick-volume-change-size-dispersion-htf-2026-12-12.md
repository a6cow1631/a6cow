# tick-volume-change-size-dispersion-htf — Track 1 TVCSD

整理時間：2026-12-12 12:54（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-change-size-dispersion-htf-3a4a` · PR #1105  
Tip SHA：`89812f9ae6cfd403bcd6a21734bc8f97f8e37e4e`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL 0/6 is not the seal. This note records the local reseal.

## 上游
- #1103 TVCSR：ZERO_FAMILY_EXHAUSTED 0／24；sealed `d19336fdc1aa0211eba680138c8a79653890efab`
- Git base and merge-base equal that seal.
- GitHub stack object base is the #1095 seal. The required git check is the #1103 seal.
- #1096, #1094, and #1104 are not ancestors.
- #1104, #1096, and #1094 stay open and unsealed.
- #1103 stays sealed.

## 機制
- Live series：sign(window close displacement) × coefficient of variation of look-window absolute tick-volume changes
- Floor TVCSD_FLOOR = 0.95
- Modes：TvcsdFail／TvcsdClear／TvcsdBoth
- Implemented in `compute_tvcsd_z_level`. Strategy calls that function.
- Not close-step size dispersion, not change-size dispersion of close steps, not volume-change size rank, and not volume-level dispersion.
- Geometry assert：GEOM_OK
- Wave32 bar caches present for EURUSD, GBPUSD, XAUUSD, XAGUSD

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVCSDHTF_PRESCREEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.0433%/日**（XAUUSD H1 TvcsdClear，n_is=28，e_is=−0.4369，e_oos=+0.3893；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

All six prescreen cells have e_is ≤ 0. The best nonpass cell also missed the sample gate.

## Cloud vs local
- Cloud：PRESCREEN_FAIL 0／6. Not a seal.
- Local：PRESCREEN_FAIL 0／6. This is the seal.

## Evidence
`research/evidence/thick_edge_tick_volume_change_size_dispersion_htf_2026_12_12/`  
local run log：`research/evidence/_tvcsd_seal_run.log`  
cloud screen log retained：`research/evidence/_tvcsd_prescreen_run.log`
