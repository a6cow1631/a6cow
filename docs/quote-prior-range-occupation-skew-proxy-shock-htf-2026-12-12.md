# quote-prior-range-occupation-skew-proxy-shock-htf — Track2 Q2FL

整理時間：2026-12-12 08:20（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2fl-quote-prior-range-occupation-skew-proxy-shock-htf-a730` · PR #958  
Tip SHA：`b68ca014`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #954 QRBE：PRESCREEN_FAIL 0／6（best proxy ~0.0409%/d 未准入）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 升满 24 |
| 預篩命中 | XAUUSD H1 QprosBoth n_is=219 e_is=+0.0081 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_QPROSHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳日率代理 | ≈**0.0391%/日**（XAUUSD H1 QprosBoth，best_positive_oos_proxy_nonpass_not_admitted；e_is_knife／IS≪OOS）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 0／24；≠QRBE/#954 ≠OVD/#646 ≠close-path stats；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`（唔再串 boundary-extension rename 或 close-path 統計）。

## Evidence
`research/evidence/thick_edge_quote_prior_range_occupation_skew_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qpros_seal_run.log`
