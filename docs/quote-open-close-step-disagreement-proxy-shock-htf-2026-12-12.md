# quote-open-close-step-disagreement-proxy-shock-htf — Track2 Q2GB

整理時間：2026-12-12 09:01（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gb-quote-open-close-step-disagreement-proxy-shock-htf-a730` · PR #1014  
Tip SHA：`3e6279ec`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1010 QCIPB：ZERO 0／24（best nonpass proxy ~0.0216%/d 未准入）；sealed `fa2eea3c`

## 機制
- Open step = `open[k] − open[k−1]`
- Close step = `close[k] − close[k−1]`
- Hit = both steps nonzero and signs differ
- series = hit share over WIN=24
- Modes：QocsdFail／QocsdClear／QocsdBoth
- Geometry assert：GEOM_OK

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 升满 24 |
| 預篩命中 | XAUUSD H1 QocsdClear n_is=60 e_is=+0.4069 |
| 過閘 | **0／24** |
| 近失 | XAUUSD H1 QocsdClear n_is=60 e_is=+0.4069 e_oos=+0.3550；n_is<100 |
| 狀態 | `THICK_EDGE_QOCSDHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳日率代理 | ≈**0.0498%/日**（XAUUSD H1 QocsdClear，best_positive_oos_proxy_nonpass_not_admitted）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 0／24；open-step vs close-step ≠QCIPB/#1010 ≠QRSR/#1005；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`。

## Evidence
`research/evidence/thick_edge_quote_open_close_step_disagreement_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qocsd_seal_run.log`
