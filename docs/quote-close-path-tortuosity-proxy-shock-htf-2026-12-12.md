# quote-close-path-tortuosity-proxy-shock-htf — Track2 Q2FI

整理時間：2026-12-12 08:13（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2fi-quote-close-path-tortuosity-proxy-shock-htf-a730` · PR #948  
Tip SHA：`74d4eca3`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #944 QBCT：ZERO 0／24（best proxy ~0.0193%/d 未准入）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔升满 24 |
| 預篩格 | EURUSD H1 QcptClear n_is=47 e_is=+0.1904（n_is<50）；其餘五格 e_is≤0 |
| 過閘 | **0／6**（full 24 skipped） |
| 狀態 | `THICK_EDGE_QCPTHTF_PRQCPTTREEN_FAIL` |
| 最佳日率代理 | ≈**0.1386%/日**（XAUUSD H1 QcptBoth，best_positive_oos_proxy_nonpass_not_admitted；IS≪OOS）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
預篩 FAIL；≠QBCT/#944 ≠REP/#641 ≠wick share；唔假槓桿；唔放寬閘。  
下一：`quote-close-sign-change-rate-proxy-shock-htf`。

## Evidence
`research/evidence/thick_edge_quote_close_path_tortuosity_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qcpt_seal_run.log`
