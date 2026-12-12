# quote-absolute-return-time-centroid-proxy-shock-htf — Track2 Q2GW

整理時間：2026-12-12 11:47（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gw-quote-absolute-return-time-centroid-proxy-shock-htf-a730` · PR #1068  
Tip SHA：`d3c6b470`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1066 QVCUR：ZERO 0／24（best nonpass ≈0.0397%/d 未准入）；sealed `05a8bf03228b2a9e5a5634a2cd8f38b61089a9b2`
- Base 係 #1066 seal。GitHub stack_on #1066 被拒，因為 #1067 已坐喺 #1066 上面。本 tip 唔係 stack 喺未封 #1067。
- #1067 Q2GV 維持開、未封。本 tip 冇取 #1067 檔案。
- #1033 維持未封。本 tip 冇取 #1033 檔案。

## 機制
- Live series：absolute close-to-close step mass centroid inside WIN=24, divided by WIN−1
- 0 = absolute-return mass on the oldest bar；1 = absolute-return mass on the newest bar
- require fully finite closes, at least 4 positive absolute steps, and a positive step sum
- Modes：QartcFail／QartcClear／QartcBoth
- Wave32 bar caches present under `research/evidence/wave32_nonoil_2026_12_09/bars/` for EURUSD, GBPUSD, XAUUSD, XAGUSD
- Geometry assert：GEOM_OK（numpy corr warning on the opening synthetic；assert itself passed）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | 六格 e_is 全部 ≤0；冇一格同時 n_is≥50 同 e_is>0 |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_QARTCHTF_PRQARTCEEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.0772%/日**（XAUUSD H1 QartcFail，n_is=236，e_is=−0.0483，e_oos=+0.1016；e_is≤0, IS≪OOS）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
預篩 0／6，absolute-return time centroid ≠QVTC/#1024 ≠Q2GV/#1067；唔假槓桿；唔放寬閘。其餘 18 格未掃。  
下一：`next-class-chosen-at-seal`。

## Evidence
`research/evidence/thick_edge_quote_absolute_return_time_centroid_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qartc_seal_run.log`
