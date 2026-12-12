# close-step-shrink-share-htf — Track 1 CSHR

整理時間：2026-12-12 11:59（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/close-step-shrink-share-htf-3a4a` · PR #1076  
Tip SHA：`979d3d7f48628c0964bc6485bdd2abef64b88463`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not the seal. This note records the local reseal.

## 上游
- #1072 CPET：PRESCREEN_FAIL 0／6；best nonpass ≈0.0137%/d 未准入；sealed `08cf01d97bf935b05436cd1ea74d682b865e2cde`
- Base 係 #1072 seal。merge-base of tip with that seal equals `08cf01d97`。
- #1074 close-move-volume-share stays open and unsealed. #1074 head `efe066fd` is not an ancestor. Tip tree has no close-move-volume-share files.
- #1071, #1069, #1067, and #1033 stay unsealed.

## 機制
- Live series：sign(window close displacement) × fraction of consecutive close steps whose absolute size is smaller than the previous close step
- Floor CSHR_FLOOR = 0.50
- Modes：CshrFail／CshrClear／CshrBoth
- Not a high-volume or median-volume split of close-step path
- Geometry assert：GEOM_OK
- Wave32 bar caches present for EURUSD, GBPUSD, XAUUSD, XAGUSD

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 開滿 24 |
| 預篩命中 | EURUSD H1 CshrBoth n_is=118 e_is=+0.0500 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_CSHRHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘日率代理 | ≈**0.0539%/日**（XAUUSD H1 CshrBoth，n_is=126，e_is=−0.0164，e_oos=+0.1377；e_is≤0）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
預篩 1／6 後滿掃 0／24。close-step shrink share ≠ body-length-acceleration ≠ close-turn-density ≠ #1074 high-volume path share。唔假槓桿；唔放寬閘。

## Evidence
`research/evidence/thick_edge_close_step_shrink_share_htf_2026_12_12/`  
local run log：`research/evidence/_cshr_seal_run.log`  
cloud screen log retained：`research/evidence/_cshr_prescreen_run.log`
