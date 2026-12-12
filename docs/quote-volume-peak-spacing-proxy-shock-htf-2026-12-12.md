# quote-volume-peak-spacing-proxy-shock-htf — Track2 Q2FW

整理時間：2026-12-12 08:43（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2fw-quote-volume-peak-spacing-proxy-shock-htf-a730` · PR #991  
Tip SHA：`73c534d4`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #988 QOBVS：PRESCREEN_FAIL 0／6（best proxy ~0.0061%/d 未准入）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 升满 24 |
| 預篩命中 | EURUSD H1 QvpsBoth n_is=208 e_is=+0.0075 |
| 過閘 | **0／24** |
| 近失 | EURUSD H1 QvpsBoth n_is=208 e_is=+0.0075 e_oos=−0.0820；`e_is_knife<0.03` 且 e_oos≤0 |
| 狀態 | `THICK_EDGE_QVPSHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳日率代理 | ≈**0.1274%/日**（XAUUSD H1 QvpsBoth，best_positive_oos_proxy_nonpass_not_admitted）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 0／24；≠QOBVS/#988 ≠OVD ≠QVRB/#984；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`（唔再串 overlap-bar volume share、overlap size 或 recovery-bars rename）。

## Evidence
`research/evidence/thick_edge_quote_volume_peak_spacing_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qvps_seal_run.log`
