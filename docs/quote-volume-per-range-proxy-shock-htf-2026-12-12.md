# quote-volume-per-range-proxy-shock-htf — Track2 Q2FP

整理時間：2026-12-12 08:28（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2fp-quote-volume-per-range-proxy-shock-htf-a730` · PR #970  
Tip SHA：`ea133641`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #967 QBRD：PRESCREEN_FAIL 0／6（best proxy ~0.1159%/d 未准入）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 升满 24 |
| 預篩命中 | XAUUSD H1 QvprClear n_is=54 e_is=+0.1018 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_QVPRHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳日率代理 | ≈**0.1011%/日**（XAUUSD H4 QvprFail，best_positive_oos_proxy_nonpass_not_admitted；IS≪OOS）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 0／24；≠QBRD/#967 ≠QRCVS/#962 ≠relative-volume already sealed；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`（唔再串 body/range geometry rename）。

## Evidence
`research/evidence/thick_edge_quote_volume_per_range_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qvpr_seal_run.log`
