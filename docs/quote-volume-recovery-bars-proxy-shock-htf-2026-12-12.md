# quote-volume-recovery-bars-proxy-shock-htf — Track2 Q2FU

整理時間：2026-12-12 08:39（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2fu-quote-volume-recovery-bars-proxy-shock-htf-a730` · PR #984  
Tip SHA：`14d2bff7`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #981 QEBVS：PASS_BELOW_0P61 1／24（best passer ~0.0238%/d 未准入）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 升满 24 |
| 預篩命中 | XAUUSD H1 QvrbBoth n_is=209 e_is=+0.0203 |
| 過閘 | **0／24** |
| 近失 | XAUUSD H1 QvrbBoth n_is=209 e_is=+0.0203 e_oos=+0.3104；`e_is_knife<0.03` 且 IS≪OOS |
| 狀態 | `THICK_EDGE_QVRBHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳日率代理 | ≈**0.1996%/日**（XAUUSD H1 QvrbBoth，best_positive_oos_proxy_nonpass_not_admitted）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 0／24；≠QEBVS/#981 ≠RELVB ≠clock-hour volume；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`（唔再串 extreme-bar volume share、relative volume burst 或 clock-hour volume rename）。

## Evidence
`research/evidence/thick_edge_quote_volume_recovery_bars_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qvrb_seal_run.log`
