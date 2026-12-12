# quote-close-in-prior-body-proxy-shock-htf — Track2 Q2GA

整理時間：2026-12-12 08:58（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2ga-quote-close-in-prior-body-proxy-shock-htf-a730` · PR #1010  
Tip SHA：`a8a04a60`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1005 QRSR：ZERO 0／24（best nonpass proxy ~0.1058%/d 未准入）；sealed `34b84efa`

## 機制
- Prior body = `[min(open, close), max(open, close)]` of the previous bar
- Hit = current close strictly inside that prior body
- Zero-width prior body is not a hit
- series = hit share over WIN=24
- Modes：QcipbFail／QcipbClear／QcipbBoth
- Geometry assert：GEOM_OK

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **3／6** → 升满 24 |
| 預篩命中 | EURUSD H1 QcipbClear n_is=57 e_is=+0.1581；XAUUSD H1 QcipbFail n_is=233 e_is=+0.0335；XAUUSD H1 QcipbBoth n_is=257 e_is=+0.0032 |
| 過閘 | **0／24** |
| 近失 | XAUUSD H1 QcipbFail n_is=233 e_is=+0.0335 e_oos=−0.1203；OOS_decay |
| 狀態 | `THICK_EDGE_QCIPBHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳日率代理 | ≈**0.0216%/日**（XAUUSD H4 QcipbFail，best_positive_oos_proxy_nonpass_not_admitted）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 0／24；two-bar body containment ≠QRSR/#1005 ≠QLRS/#997 ≠QPCC/#964；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`。

## Evidence
`research/evidence/thick_edge_quote_close_in_prior_body_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qcipb_seal_run.log`
