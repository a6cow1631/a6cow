# close-volume-step-agree-htf — Track 1 CVSA

整理時間：2026-12-12 12:09（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/close-volume-step-agree-htf-3a4a` · PR #1084  
Tip SHA：`764ef0f2c3ce4bbf5220622f81929a24a6910663`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not the seal. This note records the local reseal.

## 上游
- #1081 TVQR：PRESCREEN_FAIL 0／6；sealed `3c23fdab1bf2a0c40168b6ef98f721eadf03eb77`
- Git base is that seal. Merge-base equals `3c23fdab`.
- GitHub stack did not attach. Allowed because the merge-base is the #1081 seal.
- #1082 stays open and unsealed. Its head is not an ancestor.
- #1083, #1074, #1071, #1069, #1067, and #1033 are not ancestors.

## 機制
- Live series：sign(window close displacement) × fraction of bars where the close step and the tick-volume step share the same nonzero sign
- Floor CVSA_FLOOR = 0.51
- Modes：CvsaFail／CvsaClear／CvsaBoth
- Implemented loop counts bars where `sign(Δclose)` equals `sign(Δtick_volume)` and both steps are nonzero. It does not rank close and volume levels, compare close-step sign with range-step sign, compute a volume-time centroid, or take a late volume share.
- Geometry assert：GEOM_OK
- Wave32 bar caches present for EURUSD, GBPUSD, XAUUSD, XAGUSD

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_CVSAHTF_PRESCREEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.0776%/日**（XAUUSD H1 CvsaBoth，n_is=82，e_is=−0.1521，e_oos=+0.1793；e_is≤0 so not a prescreen hit）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

All six prescreen cells have e_is≤0.

## Evidence
`research/evidence/thick_edge_close_volume_step_agree_htf_2026_12_12/`  
local run log：`research/evidence/_cvsa_seal_run.log`  
cloud screen log retained：`research/evidence/_cvsa_prescreen_run.log`
