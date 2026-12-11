# 蟑螂資金帶轉換 — cockroach-equity-band-transition-s0-s1-htf — 2026-12-11

整理時間：2026-12-11 23:55（香港時間 UTC+8）  
性質：**L3 密封 dry-run 真屏**（本機）  
對齊：AC-441／AC-448  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 一句

**CEBT＝S0↔S1 滯後 dry-run；≠ 1k ERS 階梯；密封 24／24；唔 mint 日率、唔抬 claimable。**

## 24 本

`hysteresis_profile ∈ {Default, TightBuf, WideBuf}` ×  
`equity_path ∈ {ClimbS0toS1, DropS1toS0, OscillateBand, FlatS0}` ×  
`seed_mode ∈ {PreS0Seed1k, StartS0}` = **24**

## 密封成績

| 項 | 值 |
|---|---|
| 過閘 | **24／24** |
| day_rate | **0**（ops 殼唔 mint） |
| claimable | **維持 0.2782%/日** |
| 下一 | **PXC**（`feature-interaction-ptis-x-ctc-htf`）真邊 |

證據：`research/evidence/thick_edge_cockroach_equity_band_transition_htf_2026_12_11/`
