# bollinger-width-shock-htf — Track2 Q2T

整理時間：2026-12-12 02:37（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2t-bollinger-width-shock-htf-a730` · PR #492  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- Q2S Donchian #491：ZERO_FAMILY_EXHAUSTED 0／24

## Tip 修補
Wave／seal／role 殘留 `TRUE_STRENGTH_INDEX` → 改為 `BOLLINGER_WIDTH`。

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔升满 24 |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_BBWHTF_PRESCREEN_FAIL` |
| 近失代理 | ≈0.0115%/日（唔准入） |
| claimable | **≈0.2782%/日**（唔升級） |

Evidence：`research/evidence/thick_edge_bollinger_width_shock_htf_2026_12_12/`  
下一非同構：`atr-percentile-shock-htf`。
