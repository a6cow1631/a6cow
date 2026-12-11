# 蟑螂資金帶轉換 — cockroach-equity-band-transition-s0-s1-htf — 2026-12-11

整理時間：2026-12-11 23:55（香港時間 UTC+8）  
性質：**L3 OPENED**（PRBA 密封後自動開）  
對齊：AC-441／AC-448  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 一句

**CEBT＝S0↔S1 滯後 dry-run；≠ 1k ERS 階梯；≠ PRBA 份額；唔 mint 日率。**

## 24 本（已 declare）

`hysteresis_profile ∈ {Default, TightBuf, WideBuf}` ×  
`equity_path ∈ {ClimbS0toS1, DropS1toS0, OscillateBand, FlatS0}` ×  
`seed_mode ∈ {PreS0Seed1k, StartS0}` = **24**

碼：`lib/a6port/cockroach_equity_band_transition.py`；  
`lib/a6research/cockroach_equity_band_transition_htf_strats_v1.py`  
狀態：`CEBT_OPENED_AFTER_PRBA` — 待密封真屏。
