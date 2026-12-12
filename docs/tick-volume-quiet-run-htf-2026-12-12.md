# tick-volume-quiet-run-htf — Track 1 TVQR

整理時間：2026-12-12 12:05（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-quiet-run-htf-3a4a` · PR #1081  
Tip SHA：`5d4ff418c316c785efe53a15c57fb6f81f35dd57`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not the seal. This note records the local reseal.

## 上游
- #1077 CAVS：PRESCREEN_FAIL 0／6；best nonpass ≈0.0531%/d 未准入；sealed `c03ca9309acd558ee869fca162c367c916876fc9`
- Base 係 #1077 seal。merge-base of tip with that seal equals `c03ca9309`。
- #1074, #1071, #1069, #1067, and #1033 stay unsealed. #1079 is not an ancestor. None of those heads is an ancestor of this tip.

## 機制
- Live series：sign(window close displacement) × longest consecutive run of bars whose tick volume sits below the window median, divided by look length
- Floor TVQR_FLOOR = 0.22
- Modes：TvqrFail／TvqrClear／TvqrBoth
- Quiet bar is tick volume strictly below the window median. Not tick-volume persistence, not tick-arrival burst, not signed-tick-run, not a close-step volume share.
- Geometry assert：GEOM_OK
- Wave32 bar caches present for EURUSD, GBPUSD, XAUUSD, XAGUSD

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVQRHTF_PRESCREEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.0217%/日**（XAUUSD H1 TvqrClear，n_is=24，e_is=+0.0707，e_oos=+0.2064；n_is<50 so not a prescreen hit）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
預篩 0／6，滿 24 跳過。XAUUSD H1 TvqrClear has e_is>0 but n_is=24, below the 50-trade gate. 唔假槓桿；唔放寬閘。

## Evidence
`research/evidence/thick_edge_tick_volume_quiet_run_htf_2026_12_12/`  
local run log：`research/evidence/_tvqr_seal_run.log`  
cloud screen log retained：`research/evidence/_tvqr_prescreen_run.log`
