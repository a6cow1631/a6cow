# roll-cov-proxy-shock-htf — Track2 Q2CA

整理時間：2026-12-12 04:55（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2ca-roll-cov-proxy-shock-htf-a730` · PR #664  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #662 VPT：ZERO_FAMILY_EXHAUSTED 0／24

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 升满 24 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_RCVHTF_ZERO_FAMILY_EXHAUSTED` |
| 近失代理 | ≈0.0156%/日（唔准入；`XAGUSD-RCVHTF-H4-RcvBoth`） |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
預篩命中後全族耗盡 0／24；唔假槓桿；唔放寬閘。  
下一最短非指標：`corwin-schultz-proxy-shock-htf`。

## Evidence
`research/evidence/thick_edge_roll_cov_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_rcv_seal_run.log`
