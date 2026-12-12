# quote-high-volume-absolute-return-share-proxy-shock-htf — Track2 Q2GY

整理時間：2026-12-12 11:55（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gy-quote-high-volume-absolute-return-share-proxy-shock-htf-a730` · PR #1073  
Tip SHA：`14cf4636`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1068 QARTC：PRESCREEN_FAIL 0／6；best nonpass ≈0.0772%/d 未准入；sealed `43422c35eda87f045ff277b0a442c312fd01f335`
- Base 係 #1068 seal。merge-base of tip with that seal equals `43422c35`。
- #1069 Q2GX 維持開、未封。#1069 head `4aa92361` is not an ancestor of this tip. Tip tree has no absolute-return-time-spread files.
- #1071, #1067, and #1033 stay unsealed.

## 機制
- Live series：absolute close-step mass on bars with tick volume strictly above the WIN=24 median tick volume, divided by total absolute close-step mass
- 0 = absolute-return mass on bars at or below median volume；1 = absolute-return mass on bars strictly above median volume
- require fully finite closes and volumes, at least 4 positive absolute steps, a positive step sum, and at least one bar strictly above the median volume
- Modes：QhvarsFail／QhvarsClear／QhvarsBoth
- Geometry assert：GEOM_OK（numpy corr warning on a flat peer；assert itself passed）
- Wave32 bar caches present for EURUSD, GBPUSD, XAUUSD, XAGUSD

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 開滿 24 |
| 預篩命中 | XAUUSD H1 QhvarsClear n_is=54 e_is=+0.2820；XAUUSD H1 QhvarsBoth n_is=241 e_is=+0.0221 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_QHVARSHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘日率代理 | ≈**0.0468%/日**（XAUUSD H1 QhvarsClear，n_is=54，e_is=+0.2820，e_oos=+0.4210；n_is<100）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
預篩 2／6 後滿掃 0／24。high-volume absolute-return share ≠QPVCR/#1039 ≠QARTC/#1068 ≠Q2GX/#1069。唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`。

## Evidence
`research/evidence/thick_edge_quote_high_volume_absolute_return_share_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qhvars_seal_run.log`
