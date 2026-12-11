# 組合風險預算分配 — portfolio-risk-budget-allocator-htf — 2026-12-11

整理時間：2026-12-11 23:55（香港時間 UTC+8）  
性質：**L3 密封真屏**（本機）  
對齊：AC-441／AC-448  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 一句

**PRBA＝固定 risk_budget$ 跨袖濃度硬頂＋多樣性軟底；≠ ERS／RVB／OSSO。密封 24／24；唔抬 claimable。**

## 24 本

`cap_profile ∈ {Default, TightCap, WideCap}` ×  
`ask_scheme ∈ {ClaimableHeavy, EqualAsk, ResearchTilt, ProductMix}` ×  
`sleeve_universe ∈ {PtisrcSolo, PtisrcPlusResearch}` = **24**

## 密封成績

| 項 | 值 |
|---|---|
| 過閘 | **24／24** |
| best day_rate proxy | ≈**0.1582%/日** |
| claimable | **維持 0.2782%/日**（唔升級） |
| ENABLE／AllowSend | false／false |
| 下一 | **CEBT**（`cockroach-equity-band-transition-s0-s1-htf`） |

證據：`research/evidence/thick_edge_portfolio_risk_budget_allocator_htf_2026_12_11/`  
碼：`lib/a6port/portfolio_risk_budget_allocator.py`；`lib/a6research/portfolio_risk_budget_allocator_htf_*.py`
