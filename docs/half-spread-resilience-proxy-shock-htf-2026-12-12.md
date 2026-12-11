# half-spread-resilience-proxy-shock-htf — Track2 Q2BK

整理時間：2026-12-12 04:16（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2bk-half-spread-resilience-proxy-shock-htf-a730` · PR #626  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #620 ESP：ZERO_FAMILY_EXHAUSTED 0／24

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **4／6** → 升满 24 |
| 過閘 | **2／24** |
| 狀態 | `THICK_EDGE_HSRHTF_PASS_BELOW_0P61` |
| 最佳日率代理 | ≈0.0448%/日（`XAUUSD-HSRHTF-H1-HsrFail`；唔升級） |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
有過閘但遠低於 0.61%/日 → PASS_BELOW；唔假槓桿；唔放寬閘。  
下一最短非指標：`liquidity-consumption-proxy-shock-htf`。

## Evidence
`research/evidence/thick_edge_half_spread_resilience_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_hsr_seal_run.log`
