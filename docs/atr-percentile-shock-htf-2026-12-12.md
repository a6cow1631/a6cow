# atr-percentile-shock-htf — Track2 Q2U

整理時間：2026-12-12 02:38（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2u-atr-percentile-shock-htf-a730` · PR #493  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- Q2T Bollinger #492：PRESCREEN_FAIL 0／6

## Tip 修補
Wave／seal／role 殘留 `TRUE_STRENGTH_INDEX` → 改為 `ATR_PERCENTILE`。
Rebased onto sealed Bollinger #492。

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 升满 24 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_ATRPHTF_ZERO_FAMILY_EXHAUSTED` |
| 近失代理 | ≈0.0472%/日（唔准入；GBPUSD H1 ApBoth） |
| claimable | **≈0.2782%/日**（唔升級） |

Evidence：`research/evidence/thick_edge_atr_percentile_shock_htf_2026_12_12/`  
下一非同構：`chaikin-volatility-shock-htf`。
