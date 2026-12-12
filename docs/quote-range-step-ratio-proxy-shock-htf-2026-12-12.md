# quote-range-step-ratio-proxy-shock-htf — Track2 Q2FZ

整理時間：2026-12-12 08:54（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2fz-quote-range-step-ratio-proxy-shock-htf-a730` · PR #1005  
Tip SHA：`01f86ef4`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #997 QLRS：ZERO 0／24（best nonpass proxy ~0.0412%/d 未准入）；sealed `81fcc322`

## 機制
- range = high − low
- step = min(range[k] / max(range[k−1], ε), 4)
- series = median step over WIN=24
- Modes：QrsrFail／QrsrClear／QrsrBoth
- Geometry assert：GEOM_OK

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **3／6** → 升满 24 |
| 預篩命中 | XAUUSD H1 QrsrFail n_is=202 e_is=+0.0682；QrsrClear n_is=54 e_is=+0.0552；QrsrBoth n_is=225 e_is=+0.0016 |
| 過閘 | **0／24** |
| 近失 | XAUUSD H1 QrsrFail n_is=202 e_is=+0.0682 e_oos=+0.1429；IS≪OOS is_ratio=0.478<0.6 |
| 狀態 | `THICK_EDGE_QRSRHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳日率代理 | ≈**0.1058%/日**（XAUUSD H1 QrsrBoth，best_positive_oos_proxy_nonpass_not_admitted）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 0／24；range-step class ≠QLRS/#997 ≠QVRS/#994；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`。

## Evidence
`research/evidence/thick_edge_quote_range_step_ratio_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qrsr_seal_run.log`
