# relative-volume-burst-proxy-shock-htf — Track2 Q2DI

整理時間：2026-12-12 06:28（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2di-relative-volume-burst-proxy-shock-htf-a730` · PR #785  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #784 GVOLC：ZERO_FAMILY_EXHAUSTED 0／24（gap family skipped）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔升满 24 |
| 過閘 | **0／6**（declared 24） |
| 狀態 | `THICK_EDGE_RELVBHTF_PRESCREEN_FAIL` |
| 近失代理 | ≈0.0046%/日（唔准入；`XAUUSD-RELVBHTF-H1-RelvbClear`） |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
EURUSD+XAUUSD H1 預篩 0／6（n_is≥50 ∧ e_is>0）；唔開滿 24；≠ RVOL-thrust／TOD-RVOL／TVA／#771–#784 ×vol／OPENING_GAP；唔假槓桿；唔放寬閘。  
下一：`signed-volume-burst-proxy-shock-htf`。

## Evidence
`research/evidence/thick_edge_relative_volume_burst_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_rvb_seal_run.log`
