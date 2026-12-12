# quote-absolute-return-volume-peak-lag-proxy-shock-htf — Track2 Q2GZ

整理時間：2026-12-12 12:03（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gz-quote-absolute-return-volume-peak-lag-proxy-shock-htf-a730` · PR #1079  
Tip SHA：`0a637853a30984d174d729a0755c2420c876e2ec`  
Base：`cursor/q2gy-quote-high-volume-absolute-return-share-proxy-shock-htf-a730`  
Seal parent：`df3b2189fc6afd4ef6f60332b6ebeae2aa12d932`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Geometry early ≈0.6152 is a synthetic peak-lag mean. It is not a daily rate and not the seal.

## 上游
- #1073 QHVARS：ZERO 0／24；best nonpass ≈0.0468%/d 未准入；sealed `df3b2189fc6afd4ef6f60332b6ebeae2aa12d932`
- merge-base of tip with that seal equals `df3b2189`
- #1074, #1071, #1069, #1067, #1033, #1076, and #1077 are not ancestors of this tip. #1074, #1071, #1069, #1067, and #1033 stay unsealed.

## 機制
- Live series：absolute bar distance between the most recent largest absolute close step and the most recent largest tick volume inside WIN=24, divided by WIN−1
- 0 = peaks on the same bar；1 = peaks at opposite ends
- Modes：QarvplFail／QarvplClear／QarvplBoth
- Implemented body uses last argmax of absolute close step and last argmax of tick volume. Not UVRC cross-correlation, not QHVARS high-volume absolute-return share, not QVPS volume-peak spacing, not QARTC return-time centroid.
- Geometry assert：GEOM_OK. Numpy corr warning on a flat peer; assert itself passed.
- Wave32 bar caches present for EURUSD, GBPUSD, XAUUSD, XAGUSD

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 開滿 24 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_QARVPLHTF_ZERO_FAMILY_EXHAUSTED` |
| 預篩 hit | XAUUSD H1 QarvplClear n_is=51 e_is=+0.2020；XAUUSD H1 QarvplBoth n_is=212 e_is=+0.0461。Both failed the IS-stable gate. |
| 最佳非過閘日率代理 | ≈**0.0484%/日**（XAUUSD H4 QarvplFail，n_is=106，e_is=−0.0746，e_oos=+0.1478；e_is≤0）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
預篩 2／6，滿 24 已跑，IS-stable 0／24。唔假槓桿；唔放寬閘。

## Evidence
`research/evidence/thick_edge_quote_absolute_return_volume_peak_lag_proxy_shock_htf_2026_12_12/`  
local run log：`research/evidence/_qarvpl_seal_run.log`
