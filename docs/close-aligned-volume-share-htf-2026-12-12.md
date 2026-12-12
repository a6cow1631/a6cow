# close-aligned-volume-share-htf — Track 1 CAVS

整理時間：2026-12-12 12:02（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/close-aligned-volume-share-htf-3a4a` · PR #1077  
Tip SHA：`7cdc7595376cd3abfc3efe44bf56a77a09247769`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not the seal. This note records the local reseal.

## 上游
- #1076 CSHR：ZERO 0／24；best nonpass ≈0.0539%/d 未准入；sealed `9916b8365b4e701d5d7fa8b9cc565287253d1bc3`
- Base 係 #1076 seal。merge-base of tip with that seal equals `9916b836`。
- #1074, #1071, #1069, #1067, and #1033 stay unsealed. None of those heads is an ancestor of this tip.

## 機制
- Live series：sign(window close displacement) × share of window tick volume on bars whose close step matches that displacement sign
- Floor CAVS_FLOOR = 0.57
- Modes：CavsFail／CavsClear／CavsBoth
- Not #1074 high-volume absolute close-step path share. Not signed-tick-imbalance.
- Geometry assert：GEOM_OK
- Wave32 bar caches present for EURUSD, GBPUSD, XAUUSD, XAGUSD

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_CAVSHTF_PRESCREEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.0531%/日**（XAUUSD H1 CavsFail，n_is=124，e_is=−0.0599，e_oos=+0.1539；e_is≤0）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
預篩 0／6，滿 24 跳過。All six prescreen cells have e_is≤0. 唔假槓桿；唔放寬閘。

## Evidence
`research/evidence/thick_edge_close_aligned_volume_share_htf_2026_12_12/`  
local run log：`research/evidence/_cavs_seal_run.log`  
cloud screen log retained：`research/evidence/_cavs_prescreen_run.log`
