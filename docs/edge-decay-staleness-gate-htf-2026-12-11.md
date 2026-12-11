# 邊衰減陳舊閘 — edge-decay-staleness-gate-htf — 2026-12-11

整理時間：2026-12-11 23:45（香港時間 UTC+8）  
性質：**L3 OPENED**（ECWA 密封後自動開）  
對齊：AC-441／AC-448  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 一句

**EDSG＝EHL 半生期可行動閘（WARN／SUPPRESS）；≠ 日曆 PAUSE 入場重開；≠ ECWA 成交參與。**

| 對照 | ≠ |
|---|---|
| EHL | 診斷鎖名；唔 mint |
| EDSG | 可行動 suppress／warn |
| calendar-gate | SKIP 同構；禁重開 THICK_EDGE_CALENDAR_PAUSE |

## 24 本（已 declare）

`profile ∈ {Default, Strict, Loose}` ×  
`hl_model ∈ {ExpDecay, LinearSlope, SignPersist, PeakEnvelope}` ×  
`sleeve_subset ∈ {PtisrcOnly, PtisrcPlusHhsoBase}` = **24**

碼：`lib/a6port/edge_decay_staleness_gate.py`；  
`lib/a6research/edge_decay_staleness_gate_htf_strats_v1.py`  
狀態：`EDSG_OPENED_AFTER_ECWA` — 待密封真屏。
