# quote-volume-hour-resultant-proxy-shock-htf — Track2 Q2FR

整理時間：2026-12-12 08:32（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2fr-quote-volume-hour-resultant-proxy-shock-htf-a730` · PR #975  
Tip SHA：`7674f12d`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #972 QVSK：PASS_BELOW_0P61 2／24（best passer ~0.0291%/d 未准入）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 升满 24 |
| 預篩命中 | XAUUSD H1 QvhrFail n_is=233 e_is=+0.0039；XAUUSD H1 QvhrBoth n_is=248 e_is=+0.0114 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_QVHRHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳日率代理 | ≈**0.0249%/日**（XAUUSD H4 QvhrBoth，best_positive_oos_proxy_nonpass_not_admitted；OOS_decay）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 0／24；≠QVSK/#972 ≠Fano ≠calendar month/weekday/holiday；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`（唔再串 clock-hour volume rename）。

## Evidence
`research/evidence/thick_edge_quote_volume_hour_resultant_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qvhr_seal_run.log`
