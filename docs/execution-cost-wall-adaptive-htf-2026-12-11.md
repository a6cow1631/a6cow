# 執行成本牆自適應 — execution-cost-wall-adaptive-htf — 2026-12-11

整理時間：2026-12-11 23:45（香港時間 UTC+8）  
性質：**L3 密封真屏**（本機）  
對齊：AC-441／AC-448  
**ENABLE=false**；cost×1.5 **唔放寬**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 一句

**ECWA＝入場後按實現滑價／預期成本牆調參與度；≠ 重開 HCW 入場，≠ HHSO 持倉期。密封 24／24 過閘；唔抬 claimable。**

| 對照 | ≠ |
|---|---|
| HCW | 入場 CLEAR／FAIL |
| HHSO | Tight／Base／Wide time_stop |
| ECWA | post-entry clip／participation |

## 24 本

`profile ∈ {Default, TightShrink, WideAllow}` ×  
`slip_tape ∈ {HistTape, StressHiSlip, StressLoSlip, MixedRegime}` ×  
`sleeve_subset ∈ {PtisrcOnly, PtisrcPlusHhsoBase}` = **24**

## 密封成績

| 項 | 值 |
|---|---|
| 過閘 | **24／24** |
| HistTape best day_rate proxy | ≈**0.1582%/日** |
| claimable | **維持 0.2782%/日**（唔升級） |
| ENABLE／AllowSend | false／false |
| 下一 | **EDSG**（`edge-decay-staleness-gate-htf`） |

證據：`research/evidence/thick_edge_execution_cost_wall_adaptive_htf_2026_12_11/`  
碼：`lib/a6port/execution_cost_wall_adaptive.py`；`lib/a6research/execution_cost_wall_adaptive_htf_*.py`
