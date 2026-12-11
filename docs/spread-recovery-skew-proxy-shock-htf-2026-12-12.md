# spread-recovery-skew-proxy-shock-htf — Track2 Q2ED

整理時間：2026-12-12 07:40（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2ed-spread-recovery-skew-proxy-shock-htf-a730` · PR #854  
Tip SHA：`b1d97cd2`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #851 QRS：PRESCREEN_FAIL 0／6

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 升满 24 |
| 過閘 | **1／24** |
| 狀態 | `THICK_EDGE_SRSHTF_PASS_BELOW_0P61` |
| 過閘格 | `XAUUSD-SRSHTF-H1-SrsFail` |
| 日率代理 | ≈0.0243%/日 ≪0.6110%/日（唔准入） |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
有過閘但遠低於 0.61%/日；≠QRA/#851 ≠MRH/#848 ≠ESC/#817；唔假槓桿；唔放寬閘。  
下一：`bid-ask-recovery-lag-proxy-shock-htf`。

## Evidence
`research/evidence/thick_edge_spread_recovery_skew_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_srsk_seal_run.log`
