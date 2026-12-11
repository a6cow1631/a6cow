# hidden-liquidity-reveal-proxy-shock-htf — Track2 Q2DW

整理時間：2026-12-12 07:05（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2dw-hidden-liquidity-reveal-proxy-shock-htf-a730` · PR #835  
Tip SHA：`f86101ec`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #832 RLS：ZERO_FAMILY_EXHAUSTED 0／24

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 升满 24 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_HLRHTF_ZERO_FAMILY_EXHAUSTED` |
| 近失代理 | ≈0.0412%/日（唔准入；`EURUSD-HLRHTF-H4-HlrClear`） |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
預篩命中後全族耗盡 0／24；≠RLS/#832 ≠QPD ≠WKI；唔假槓桿；唔放寬閘。  
下一：`visible-depth-thinning-proxy-shock-htf`。

## Evidence
`research/evidence/thick_edge_hidden_liquidity_reveal_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_hlr_seal_run.log`
