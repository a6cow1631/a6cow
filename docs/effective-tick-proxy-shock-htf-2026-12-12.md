# effective-tick-proxy-shock-htf — Track2 Q2CH

整理時間：2026-12-12 05:13（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2ch-effective-tick-proxy-shock-htf-a730` · PR #691  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #686 PSL：PRESCREEN_FAIL 0／6

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 升满 24 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_ETKHTF_ZERO_FAMILY_EXHAUSTED` |
| 近失代理 | ≈0.1964%/日（唔准入；`XAUUSD-ETKHTF-H1-EtkFail`） |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
預篩命中後全族耗盡 0／24；唔假槓桿；唔放寬閘。  
下一：`holden-edge-proxy-shock-htf`（若 ≅ ETK 則跳非同構層）。

## Evidence
`research/evidence/thick_edge_effective_tick_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_etk_seal_run.log`
