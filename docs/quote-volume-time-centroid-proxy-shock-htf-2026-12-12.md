# quote-volume-time-centroid-proxy-shock-htf — Track2 Q2GD

整理時間：2026-12-12 09:09（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gd-quote-volume-time-centroid-proxy-shock-htf-a730` · PR #1024  
Tip SHA：`350d57dd`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1019 QESI：ZERO 0／24（best nonpass proxy ~0.0439%/d 未准入）；sealed `d18707db`

## 機制
- Series = volume-weighted bar index inside the trailing WIN=24 window, divided by WIN−1
- 0 = tick-volume mass on the oldest bar；1 = tick-volume mass on the newest bar
- Modes：QvtcFail／QvtcClear／QvtcBoth
- Geometry assert：GEOM_OK（numpy corr warning on the flat-series synthetic；assert itself passed）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開满 24 |
| 預篩門檻 | n_is ≥ 50 ∧ e_is > 0 |
| 預篩結果 | EURUSD H1 QvtcFail n_is=201 e_is=−0.0688；QvtcClear n_is=23 e_is=−0.1165；QvtcBoth n_is=203 e_is=−0.0648。XAUUSD H1 QvtcFail n_is=224 e_is=−0.0044 e_oos=+0.2153；QvtcClear n_is=26 e_is=−0.2358；QvtcBoth n_is=230 e_is=−0.0219 |
| 過閘 | **0／6**（full 24 skipped） |
| 狀態 | `THICK_EDGE_QVTCHTF_PRQVTCREEN_FAIL` |
| 最佳日率代理 | ≈**0.1523%/日**（XAUUSD H1 QvtcFail，best_positive_oos_proxy_nonpass_not_admitted）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
小樣預篩 FAIL 0／6；full 24 skipped。Volume-time centroid ≠QESI/#1019 ≠QVRS/#994；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`。

## Evidence
`research/evidence/thick_edge_quote_volume_time_centroid_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qvtc_seal_run.log`
