# quote-range-boundary-extension-asymmetry-proxy-shock-htf — Track2 Q2FK

整理時間：2026-12-12 08:17（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2fk-quote-range-boundary-extension-asymmetry-proxy-shock-htf-a730` · PR #954  
Tip SHA：`17735439`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #951 QCSC：ZERO 0／24（best proxy ~0.0662%/d 未准入）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔升满 24 |
| 預篩格 | 六格 e_is 皆 ≤0；無一過 `n_is≥50 ∧ e_is>0` |
| 過閘 | **0／6**（full 24 skipped） |
| 狀態 | `THICK_EDGE_QRBEHTF_PRQRBETREEN_FAIL` |
| 最佳日率代理 | ≈**0.0409%/日**（XAUUSD H1 QrbeClear，best_positive_oos_proxy_nonpass_not_admitted；IS≪OOS）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
預篩 FAIL；≠QCSC/#951 ≠QCPT/#948 ≠WKI/#642；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`（唔再串 close-path 統計）。

## Evidence
`research/evidence/thick_edge_quote_range_boundary_extension_asymmetry_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qrbe_seal_run.log`
