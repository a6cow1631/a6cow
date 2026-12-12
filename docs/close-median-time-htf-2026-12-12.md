# close-median-time-htf — Track 1 CCMT

整理時間：2026-12-12 12:42（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/close-median-time-htf-3a4a` · PR #1099  
Tip SHA：`e6a8c9e8cff57a8a9a0006e84f381e060e417dda`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not the seal. This note records the local reseal.

## 上游
- #1095 CSVRF：ZERO_FAMILY_EXHAUSTED 0／24；sealed `f8e2df80b57f6a751b280a6e2df017c92d536c41`
- Git base and merge-base equal that seal.
- GitHub stack did not attach. That is allowed because the merge-base is the #1095 seal.
- #1096, #1094, #1098, #1088, #1082, #1074, and #1071 are not ancestors.
- #1096 and #1094 stay open and unsealed.
- #1098 stays sealed.

## 機制
- Live series：sign(window close displacement) × normalized index of the first look-window close nearest the window median close
- Floor CCMT_FLOOR = 0.42
- Modes：CcmtFail／CcmtClear／CcmtBoth
- Implemented in `compute_ccmt_z_level`. `np.argmin` takes the first nearest close. Strategy calls that function.
- Not close-path extreme timing, not return-time centroid, not volume-time centroid, and not tick-close median cross.
- Geometry assert：GEOM_OK
- Wave32 bar caches present for EURUSD, GBPUSD, XAUUSD, XAGUSD

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_CCMTHTF_PRESCREEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.0568%/日**（XAUUSD H1 CcmtBoth，n_is=142，e_is=−0.1644，e_oos=+0.1198；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

XAUUSD H1 CcmtClear had e_is>0 but n_is=32, below the sample gate. EURUSD H1 CcmtClear had e_is>0 but n_is=22. Full 24 was not run.

## Evidence
`research/evidence/thick_edge_close_median_time_htf_2026_12_12/`  
local run log：`research/evidence/_ccmt_seal_run.log`  
cloud screen log retained：`research/evidence/_ccmt_prescreen_run.log`
