# quote-close-step-concentration-proxy-shock-htf — Track2 Q2FJ

整理時間：2026-12-12 08:15（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2fj-quote-close-step-concentration-proxy-shock-htf-a730` · PR #951  
Tip SHA：`43418cff`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #948 QCPT：PRESCREEN_FAIL 0／6（best proxy ~0.1386%/d 未准入）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 升满 24 |
| 預篩命中 | XAUUSD H1 QcscFail n_is=226 e_is=+0.0854；XAUUSD H1 QcscBoth n_is=246 e_is=+0.0562 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_QCSCHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳日率代理 | ≈**0.0662%/日**（GBPUSD H1 QcscClear，best_positive_oos_proxy_nonpass_not_admitted；IS≪OOS）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 0／24；≠QCPT/#948 ≠VCONC/#794 ≠sign-change；唔假槓桿；唔放寬閘。  
下一：`quote-close-excursion-balance-proxy-shock-htf`。

## Evidence
`research/evidence/thick_edge_quote_close_step_concentration_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qcsc_seal_run.log`
