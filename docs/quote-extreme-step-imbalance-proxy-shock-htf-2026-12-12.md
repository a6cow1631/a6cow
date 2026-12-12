# quote-extreme-step-imbalance-proxy-shock-htf — Track2 Q2GC

整理時間：2026-12-12 09:04（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gc-quote-extreme-step-imbalance-proxy-shock-htf-a730` · PR #1019  
Tip SHA：`a3ab178f`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1014 QOCSD：ZERO 0／24（best nonpass proxy ~0.0498%/d 未准入）；sealed `7bdce1aa`

## 機制
- High step = `|high[k] − high[k−1]|`
- Low step = `|low[k] − low[k−1]|`
- series = median(high step − low step) over WIN=24
- Modes：QesiFail／QesiClear／QesiBoth
- Geometry assert：GEOM_OK

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 升满 24 |
| 預篩命中 | XAUUSD H1 QesiFail n_is=220 e_is=+0.0062 |
| 過閘 | **0／24** |
| 近失 | XAUUSD H1 QesiFail n_is=220 e_is=+0.0062 e_oos=−0.0618；e_is_knife and OOS_decay |
| 狀態 | `THICK_EDGE_QESIHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳日率代理 | ≈**0.0439%/日**（XAUUSD H4 QesiFail，best_positive_oos_proxy_nonpass_not_admitted）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 0／24；extreme-step magnitude ≠QOCSD/#1014 ≠QCIPB/#1010；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`。

## Evidence
`research/evidence/thick_edge_quote_extreme_step_imbalance_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qesi_seal_run.log`
