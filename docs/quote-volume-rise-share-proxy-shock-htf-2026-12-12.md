# quote-volume-rise-share-proxy-shock-htf — Track2 Q2FX

整理時間：2026-12-12 08:45（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2fx-quote-volume-rise-share-proxy-shock-htf-a730` · PR #994  
Tip SHA：`105ed824`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #991 QVPS：ZERO 0／24（best nonpass proxy ~0.1274%/d 未准入）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **4／6** → 升满 24 |
| 預篩命中 | EURUSD H1 QvrsClear n_is=55 e_is=+0.0560；XAUUSD H1 QvrsFail n_is=230 e_is=+0.0459；XAUUSD H1 QvrsClear n_is=62 e_is=+0.2463；XAUUSD H1 QvrsBoth n_is=245 e_is=+0.0373 |
| 過閘 | **0／24** |
| 近失 | GBPUSD H4 QvrsFail n_is=157 e_is=+0.0152 e_oos=+0.0091；只差 `e_is_knife<0.03` |
| 狀態 | `THICK_EDGE_QVRSHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳日率代理 | ≈**0.0128%/日**（GBPUSD H1 QvrsClear，best_positive_oos_proxy_nonpass_not_admitted）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 0／24；≠QVPS/#991 ≠QOBVS/#988；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`。本密封後離開 tick-volume-only 系列（share、spacing、stretch、peak、rise）；下一 class 要用另一機制。

## Evidence
`research/evidence/thick_edge_quote_volume_rise_share_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qvrs_seal_run.log`
