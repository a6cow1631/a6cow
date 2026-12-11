# 組合風險預算分配 — portfolio-risk-budget-allocator-htf — 2026-12-11

整理時間：2026-12-11 23:50（香港時間 UTC+8）  
性質：**L3 OPENED**（EDSG 密封後自動開）  
對齊：AC-441／AC-448  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 一句

**PRBA＝固定 risk_budget$ 跨袖濃度硬頂＋多樣性軟底；≠ ERS 單旋鈕；≠ RVB；≠ OSSO corr 閘。**

## 24 本（已 declare）

`cap_profile ∈ {Default, TightCap, WideCap}` ×  
`ask_scheme ∈ {ClaimableHeavy, EqualAsk, ResearchTilt, ProductMix}` ×  
`sleeve_universe ∈ {PtisrcSolo, PtisrcPlusResearch}` = **24**

碼：`lib/a6port/portfolio_risk_budget_allocator.py`；  
`lib/a6research/portfolio_risk_budget_allocator_htf_strats_v1.py`  
狀態：`PRBA_OPENED_AFTER_EDSG` — 待密封真屏。
