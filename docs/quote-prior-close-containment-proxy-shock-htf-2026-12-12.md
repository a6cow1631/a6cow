# quote-prior-close-containment-proxy-shock-htf — Track2 Q2FN

整理時間：2026-12-12 08:24（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2fn-quote-prior-close-containment-proxy-shock-htf-a730` · PR #964  
Tip SHA：`a484451e`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #962 QRCVS：ZERO 0／24（best proxy ~0.0748%/d 未准入）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開满 24 |
| 近失 | XAUUSD H1 QpccClear n_is=42 e_is=+0.0975（n_is<50） |
| 過閘 | **0／6**（宣告 24） |
| 狀態 | `THICK_EDGE_QPCCHTF_PRQPCCTREEN_FAIL` |
| 最佳日率代理 | ≈**0.0521%/日**（XAUUSD H1 QpccBoth，best_positive_oos_proxy_nonpass_not_admitted；IS≪OOS）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
預篩 FAIL 0／6；≠QRCVS/#962 ≠QPROS/#958 ≠QRBE/#954；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`（唔再串 range-change volume／occupation／boundary 或 close-path 統計）。

## Evidence
`research/evidence/thick_edge_quote_prior_close_containment_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qpcc_seal_run.log`
