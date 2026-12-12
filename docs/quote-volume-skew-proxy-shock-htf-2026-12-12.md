# quote-volume-skew-proxy-shock-htf — Track2 Q2FQ

整理時間：2026-12-12 08:30（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2fq-quote-volume-skew-proxy-shock-htf-a730` · PR #972  
Tip SHA：`382aefe4`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #970 QVPR：ZERO 0／24（best proxy ~0.1011%/d 未准入）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 升满 24 |
| 預篩命中 | XAUUSD H1 QvskBoth n_is=235 e_is=+0.0374 |
| 過閘 | **2／24** |
| 過閘格 | XAUUSD H4 QvskFail n_is=132 e_is=+0.0518 e_oos=+0.0801；XAUUSD H4 QvskBoth n_is=147 e_is=+0.0834 e_oos=+0.0464 |
| 狀態 | `THICK_EDGE_QVSKHTF_PASS_BELOW_0P61` |
| 最佳日率代理 | ≈**0.0291%/日**（XAUUSD H4 QvskFail，is_stable_passer_proxy）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 2／24；≠QVPR/#970 ≠Fano ≠HHI；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`（唔再串 volume-per-range 或 body/range geometry rename）。

## Evidence
`research/evidence/thick_edge_quote_volume_skew_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qvsk_seal_run.log`
