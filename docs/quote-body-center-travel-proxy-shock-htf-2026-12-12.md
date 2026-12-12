# quote-body-center-travel-proxy-shock-htf — Track2 Q2FH

整理時間：2026-12-12 08:11（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2fh-quote-body-center-travel-proxy-shock-htf-a730` · PR #944  
Tip SHA：`e4203221`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #942 QRRE：PRESCREEN_FAIL 0／6（best proxy ~0.0057%/d 未准入）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 升满 24 |
| 預篩命中 | XAUUSD H1 QbctClear n_is=61 e_is=+0.2915；XAUUSD H1 QbctBoth n_is=243 e_is=+0.0106 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_QBCTHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳日率代理 | ≈**0.0193%/日**（GBPUSD H4 QbctClear，best_positive_oos_proxy_nonpass_not_admitted）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 0／24；≠QRRE/#942 ≠QOCP/#902 ≠close-location drift；唔假槓桿；唔放寬閘。  
下一：`quote-wick-probe-depth-proxy-shock-htf`。

## Evidence
`research/evidence/thick_edge_quote_body_center_travel_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qbct_seal_run.log`
