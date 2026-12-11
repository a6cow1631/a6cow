# queue-position-decay-proxy-shock-htf — Track2 Q2DU

整理時間：2026-12-12 06:55（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2du-queue-position-decay-proxy-shock-htf-a730` · PR #830  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #826 DRS：ZERO_FAMILY_EXHAUSTED 0／24

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 升满 24 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_QPDHTF_ZERO_FAMILY_EXHAUSTED` |
| 近失代理 | ≈0.1234%/日（唔准入；`XAUUSD-QPDHTF-H1-QpdFail`） |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
預篩命中後全族耗盡 0／24；≠DRS/#826 ≠CRR；唔假槓桿；唔放寬閘。  
下一：`resting-liquidity-skew-proxy-shock-htf`。

## Evidence
`research/evidence/thick_edge_queue_position_decay_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qpd_seal_run.log`
