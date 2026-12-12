# quote-body-range-lag-corr-proxy-shock-htf — Track2 Q2FS

整理時間：2026-12-12 08:34（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2fs-quote-body-range-lag-corr-proxy-shock-htf-a730` · PR #978  
Tip SHA：`05343928`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #975 QVHR：ZERO 0／24（best proxy ~0.0249%/d 未准入）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **3／6** → 升满 24 |
| 預篩命中 | XAUUSD H1 QbrlFail n_is=219 e_is=+0.0792；XAUUSD H1 QbrlClear n_is=59 e_is=+0.1689；XAUUSD H1 QbrlBoth n_is=230 e_is=+0.0815 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_QBRLHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳日率代理 | ≈**0.0332%/日**（GBPUSD H1 QbrlClear，best_positive_oos_proxy_nonpass_not_admitted；IS≪OOS）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 0／24；≠QVHR/#975 ≠QBRD/#967；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`（唔再串 clock-hour volume rename）。

## Evidence
`research/evidence/thick_edge_quote_body_range_lag_corr_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qbrlc_seal_run.log`
