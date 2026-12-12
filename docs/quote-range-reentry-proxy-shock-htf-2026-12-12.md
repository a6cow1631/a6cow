# quote-range-reentry-proxy-shock-htf — Track2 Q2FG

整理時間：2026-12-12 08:09（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2fg-quote-range-reentry-proxy-shock-htf-a730` · PR #942  
Tip SHA：`4e0b2443`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #938 QOCMTE：PASS_BELOW 2／24（best passer ~0.0476%/d 未准入）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔升满 24 |
| 預篩格 | 六格 e_is 皆 ≤0；無一過 `n_is≥50 ∧ e_is>0` |
| 過閘 | **0／6**（full 24 skipped） |
| 狀態 | `THICK_EDGE_QRREHTF_PRQRREREEN_FAIL` |
| 最佳日率代理 | ≈**0.0057%/日**（XAUUSD H1 QrreClear，best_positive_oos_proxy_nonpass_not_admitted）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
預篩 FAIL；≠QOCMTE/#938 ≠QRTE ≠QME/#879；唔假槓桿；唔放寬閘。  
下一：`quote-close-location-drift-proxy-shock-htf`。

## Evidence
`research/evidence/thick_edge_quote_range_reentry_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qrre_seal_run.log`
