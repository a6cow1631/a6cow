# ease-of-movement-shock-htf — Track2 Q2L

整理時間：2026-12-12 02:30（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2l-eom-shock-htf-a730` · PR #482  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- Q2J IES #475／Q2K FI #477：皆 PRESCREEN_FAIL 0／6

## Tip 修補
Scaffold 誤把 `fi`→`eom`（`__file__`／`suffix`／`efficiency`／`definition`／`fill`／`first`／`UFIL`）；本機密封前已還原。

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 升满 24 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_EOMHTF_ZERO_FAMILY_EXHAUSTED` |
| 近失代理 | ≈0.0631%/日（唔准入；XAUUSD H4 EomFail） |
| claimable | **≈0.2782%/日**（唔升級） |

Evidence：`research/evidence/thick_edge_ease_of_movement_shock_htf_2026_12_12/`  
下一非同構：`chaikin-money-flow-shock-htf`（#484）。
