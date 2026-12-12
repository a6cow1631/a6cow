# tick-volume-change-sign-persist-htf — Track 1 TVCSP

整理時間：2026-12-12 12:48（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-change-sign-persist-htf-3a4a` · PR #1101  
Tip SHA：`9d623c6d703a461a3acba9057d7b1c1cde6ecec4`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not the seal. This note records the local reseal.

## 上游
- #1099 CCMT：PRESCREEN_FAIL 0／6；sealed `7601c92fac221a9d036ed091923375b75842fd5b`
- Git base and merge-base equal that seal.
- GitHub stack object base is the #1095 seal. The required git check is the #1099 seal.
- #1096, #1094, #1100, #1088, #1082, #1074, and #1071 are not ancestors.
- #1096 and #1094 stay open and unsealed.
- #1099 and #1100 stay sealed.

## 機制
- Live series：sign(window close displacement) × fraction of comparable look-window triples where the later tick-volume change keeps the same nonzero sign as the prior tick-volume change
- Floor TVCSP_FLOOR = 0.54
- Modes：TvcspFail／TvcspClear／TvcspBoth
- Implemented in `compute_tvcsp_z_level`. Strategy calls that function.
- Not volume-level lag-1 autocorrelation, not close-volume step-sign agreement, not volume-change versus absolute-step-change sign comparison, not median-time, and not median cross.
- Geometry assert：GEOM_OK
- Wave32 bar caches present for EURUSD, GBPUSD, XAUUSD, XAGUSD

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVCSPHTF_PRESCREEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.1042%/日**（XAUUSD H1 TvcspFail，n_is=101，e_is=−0.0803，e_oos=+0.2199；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

All six cells have e_is ≤ 0. EURUSD H1 TvcspClear n_is=49 and XAUUSD H1 TvcspClear n_is=33 also missed the sample gate. Full 24 was not run.

## Cloud vs local
- Cloud：PRESCREEN_FAIL 0／6. Not a seal.
- Local：PRESCREEN_FAIL 0／6. This is the seal.

## Evidence
`research/evidence/thick_edge_tick_volume_change_sign_persist_htf_2026_12_12/`  
local run log：`research/evidence/_tvcsp_seal_run.log`  
cloud screen log retained：`research/evidence/_tvcsp_prescreen_run.log`
