# quote-body-range-disagreement-proxy-shock-htf — Track2 Q2FO

整理時間：2026-12-12 08:26（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2fo-quote-body-range-disagreement-proxy-shock-htf-a730` · PR #967  
Tip SHA：`867e32b6`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #964 QPCC：PRESCREEN_FAIL 0／6（best proxy ~0.0521%/d 未准入）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開满 24 |
| 預篩六格 | 全格 `e_is≤0` |
| 過閘 | **0／6**（宣告 24） |
| 狀態 | `THICK_EDGE_QBRDHTF_PRQBRDTREEN_FAIL` |
| 最佳日率代理 | ≈**0.1159%/日**（XAUUSD H1 QbrdBoth，best_positive_oos_proxy_nonpass_not_admitted；IS≪OOS）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
預篩 FAIL 0／6；≠QPCC/#964 ≠QBRE/#894 ≠QRCVS/#962；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`（唔再串 containment／range cover／occupation／boundary 或 close-path 統計）。

## Evidence
`research/evidence/thick_edge_quote_body_range_disagreement_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qbrd_seal_run.log`
