# quote-absolute-return-volume-change-magnitude-gap-proxy-shock-htf — Track 2 Q2HC

整理時間：2026-12-12 12:22（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hc-quote-absolute-return-volume-change-magnitude-gap-proxy-shock-htf-a730` · PR #1090  
Tip SHA：`24bf0307899a95a9d2e8f8449d499c4c905cfd93`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not the seal. Geometry early ≈0.6234 is not a daily rate and is not the seal.

## 上游
- #1087 QARVCD：ZERO_FAMILY_EXHAUSTED 0／24；sealed `3ef6bd5efc1ba9c4f5b04d0b99561e50f6fb8d8d`
- Git base and merge-base equal that seal.
- GitHub stack object base is the older #1068 seal `43422c35eda87f045ff277b0a442c312fd01f335`. The required git check is the #1087 seal.
- #1088, #1089, #1082, #1074, #1071, #1069, #1067, and #1033 are not ancestors.

## 機制
- Live series：inside WIN=24, mean absolute difference between absolute close-step change size and tick-volume change size, each scaled by its own window mean
- Absolute close-step change size is `| |c−c−1| − |c−1−c−2| |`. Tick-volume change size is `|v−v−1|`.
- Comparable bar：both changes nonzero. Need at least 8 comparable bars.
- 0 = the two change sizes stay in the same proportion；larger = the change sizes diverge
- `compute_qarvcmg_z_level` calls `quote_absolute_return_volume_change_magnitude_gap_series`. The strategy calls `compute_qarvcmg_z_level`.
- Not #1087 sign disagreement, not #1083 rank gap, not Spearman of those ranks, not UVRC, not peak lag, not QRCPVC, not #1084 step-sign agreement.
- Modes：QarvcmgFail／QarvcmgClear／QarvcmgBoth
- Geometry assert：GEOM_OK. Early ≈0.6234, late ≈0.1667, std ≈0.3158.
- Wave32 bar caches present for EURUSD, GBPUSD, XAUUSD, XAGUSD

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 開滿 24 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_QARVCMGHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘日率代理 | ≈**0.0706%/日**（XAGUSD H1 QarvcmgFail，n_is=235，e_is=−0.0938，e_oos=+0.1015；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

Prescreen hits were EURUSD H1 QarvcmgClear (n_is=57, e_is=+0.1588, e_oos=−0.2180) and XAUUSD H1 QarvcmgClear (n_is=57, e_is=+0.1606, e_oos=−0.3048). Both later failed the admission book. No cell passed.

## Evidence
`research/evidence/thick_edge_quote_absolute_return_volume_change_magnitude_gap_proxy_shock_htf_2026_12_12/`  
local run log：`research/evidence/_qarvcmg_seal_run.log`
