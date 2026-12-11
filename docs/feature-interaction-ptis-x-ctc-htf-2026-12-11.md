# 特徵交互 PTIS×CTC — feature-interaction-ptis-x-ctc-htf — 2026-12-11

整理時間：2026-12-12 00:05（香港時間 UTC+8）  
性質：**L1 密封真屏**（本機 M5／wave）  
對齊：AC-448；父 AC-131  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 一句

**PXC＝PTIS×CTC 雙特徵 climax→fade 交互；密封 0／24 耗盡；唔抬 claimable。**

## 24 本

`symbol ∈ {EURUSD, GBPUSD, XAUUSD, XAGUSD}` × `tf ∈ {H1, H4}` ×  
`mode ∈ {PxcAgreeFade, PxcAgreeWith, PxcConflictFade}` = **24**

## 密封成績

| 項 | 值 |
|---|---|
| 過閘 | **0／24** |
| best OOS day_rate | **0** |
| claimable | **維持 0.2782%/日** |
| 狀態 | `THICK_EDGE_PXCHTF_FAMILY_EXHAUSTED` |
| 下一真邊 | **PXF**（`feature-interaction-ptis-x-fvg-htf`） |

證據：`research/evidence/thick_edge_feature_interaction_ptis_x_ctc_htf_2026_12_11/`  
碼：`lib/a6research/feature_interaction_ptis_x_ctc_htf_*.py`
