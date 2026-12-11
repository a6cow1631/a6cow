# liquidity-consumption-proxy-shock-htf — Track2 Q2BL

整理時間：2026-12-12 04:19（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2bl-liquidity-consumption-proxy-shock-htf-a730` · PR #630  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #626 HSR：PASS_BELOW 2／24 ≈0.0448%/日

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 升满 24 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_LCPHTF_ZERO_FAMILY_EXHAUSTED` |
| 近失代理 | ≈0.0754%/日（唔准入；`XAUUSD-LCPHTF-H1-LcpFail`） |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
本族 IS-stable 0 → `FAMILY_EXHAUSTED`；唔假槓桿；唔放寬閘。  
下一最短非指標：`spread-reversion-speed-proxy-shock-htf`。

## Evidence
`research/evidence/thick_edge_liquidity_consumption_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_lcp_seal_run.log`
