# quote-overlap-bar-volume-share-proxy-shock-htf — Track2 Q2FV

整理時間：2026-12-12 08:41（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2fv-quote-overlap-bar-volume-share-proxy-shock-htf-a730` · PR #988  
Tip SHA：`795c7105`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #984 QVRB：ZERO 0／24（best nonpass proxy ~0.1996%/d，IS≪OOS，未准入）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開满 24 |
| 近失 | XAUUSD H1 QobvsFail n_is=77 e_is=−0.0600；XAUUSD H1 QobvsBoth n_is=81 e_is=−0.0227（n_is≥50 但 e_is≤0）；EURUSD H1 QobvsClear n_is=1 e_is=+1.8400、XAUUSD H1 QobvsClear n_is=4 e_is=+0.4505（e_is>0 但 n_is<50） |
| 過閘 | **0／6** 預篩 |
| 狀態 | `THICK_EDGE_QOBVSHTF_PRQOBVSREEN_FAIL` |
| 最佳日率代理 | ≈**0.0061%/日**（XAUUSD H1 QobvsFail，best_positive_oos_proxy_nonpass_not_admitted）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
PRESCREEN_FAIL 0／6；≠QVRB/#984 ≠RELVB ≠OVD；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`（唔再串 recovery-bars、relative-volume burst 或 overlap-size rename）。

## Evidence
`research/evidence/thick_edge_quote_overlap_bar_volume_share_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qobvs_seal_run.log`
