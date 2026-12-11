# bid-ask-recovery-lag-proxy-shock-htf — Track2 Q2EE

整理時間：2026-12-12 07:45（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2ee-bid-ask-recovery-lag-proxy-shock-htf-a730` · PR #857  
Tip SHA：`66369bd3`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #854 SRSK：PASS_BELOW_0P61 1／24

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **3／6** → 升满 24 |
| 過閘 | **1／24** |
| 狀態 | `THICK_EDGE_BARLHTF_PASS_BELOW_0P61` |
| 過閘格 | `XAUUSD-BARLHTF-H1-BarlBoth` |
| 日率代理 | ≈0.0326%/日 ≪0.6110%/日（唔准入） |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
有過閘但遠低於 0.61%/日；≠SRS/#854 ≠QRA/#851 ≠ESC/#817；唔假槓桿；唔放寬閘。  
下一：`quote-touch-asymmetry-proxy-shock-htf`。

## Evidence
`research/evidence/thick_edge_bid_ask_recovery_lag_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_barl_seal_run.log`
