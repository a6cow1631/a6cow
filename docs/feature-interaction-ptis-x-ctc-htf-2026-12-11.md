# 特徵交互 PTIS×CTC — feature-interaction-ptis-x-ctc-htf — 2026-12-11

整理時間：2026-12-11 23:55（香港時間 UTC+8）  
性質：**真邊 OPENED**（CEBT／ops 殼連串唔抬邊後自動開）  
對齊：AC-448；父 AC-131  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 一句

**PXC＝PTIS×CTC 雙特徵交互袖；≠ 單 PTISRC；≠ ops 殼（SURV／DPS／EHL／ECWA／EDSG／PRBA／CEBT）；可抬日率路徑。**

## 前置

CTCRC 本機已密封 `FAMILY_EXHAUSTED`（22／24 scanned）→ 解凍 `FROZEN_AWAIT_CTCRC` → **OPENED_AFTER_CEBT／READY_FOR_SCREEN**。

## 24 本（已 declare）

`symbol ∈ {EURUSD, GBPUSD, XAUUSD, XAGUSD}` ×  
`tf ∈ {H1, H4}` ×  
`mode ∈ {PxcAgreeFade, PxcAgreeWith, PxcConflictFade}` = **24**

禁：日率相加堆疊；假 24 格；PAUSE 重開。  
碼：`lib/a6research/feature_interaction_ptis_x_ctc_htf_v1.py`  
狀態：待密封真屏（要 bar／wave runtime）。
