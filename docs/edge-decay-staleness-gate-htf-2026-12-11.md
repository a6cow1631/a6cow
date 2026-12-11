# 邊衰減陳舊閘 — edge-decay-staleness-gate-htf — 2026-12-11

整理時間：2026-12-11 23:50（香港時間 UTC+8）  
性質：**L3 密封真屏**（本機）  
對齊：AC-441／AC-448  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 一句

**EDSG＝EHL 半生期可行動閘（WARN／SUPPRESS）；≠ 日曆 PAUSE；≠ ECWA。密封 24／24 過閘；唔抬 claimable。**

| 對照 | ≠ |
|---|---|
| EHL | 診斷鎖名；唔 mint |
| EDSG | 可行動 suppress／warn |
| calendar-gate | SKIP 同構；禁重開 THICK_EDGE_CALENDAR_PAUSE |

## 24 本

`profile ∈ {Default, Strict, Loose}` ×  
`hl_model ∈ {ExpDecay, LinearSlope, SignPersist, PeakEnvelope}` ×  
`sleeve_subset ∈ {PtisrcOnly, PtisrcPlusHhsoBase}` = **24**

## 密封成績

| 項 | 值 |
|---|---|
| 過閘 | **24／24** |
| best emit day_rate | ≈**0.2129%/日** |
| claimable | **維持 0.2782%/日**（唔升級） |
| ENABLE／AllowSend | false／false |
| 下一 | **PRBA**（`portfolio-risk-budget-allocator-htf`） |

證據：`research/evidence/thick_edge_edge_decay_staleness_gate_htf_2026_12_11/`  
碼：`lib/a6port/edge_decay_staleness_gate.py`；`lib/a6research/edge_decay_staleness_gate_htf_*.py`
