# donchian-width-shock-htf — Track2 Q2S

整理時間：2026-12-12 02:35（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2s-donchian-width-shock-htf-a730` · PR #491  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- Q2R Keltner #490：PRESCREEN_FAIL 0／6

## Tip 修補
Wave／seal／role 殘留 `TRUE_STRENGTH_INDEX` → 改為 `DONCHIAN_WIDTH`。

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 升满 24 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_DONHTF_ZERO_FAMILY_EXHAUSTED` |
| 近失代理 | ≈0.0572%/日（唔准入；XAUUSD H4 DonBoth） |
| claimable | **≈0.2782%/日**（唔升級） |

Evidence：`research/evidence/thick_edge_donchian_width_shock_htf_2026_12_12/`  
下一非同構：`bollinger-width-shock-htf`。
