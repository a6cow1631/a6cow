# 執行成本牆自適應 — execution-cost-wall-adaptive-htf — 2026-12-11

整理時間：2026-12-11 16:50（香港時間 UTC+8）  
性質：**L3 設計＋scaffold**（雲端）  
對齊：AC-441  
**ENABLE=false**；cost×1.5 **唔放寬**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 一句

**ECWA＝入場後按實現滑價／預期成本牆調參與度；≠ 重開 HCW 入場，≠ HHSO 持倉期。**

| 對照 | ≠ |
|---|---|
| HCW | 入場 CLEAR／FAIL |
| HHSO | Tight／Base／Wide time_stop |
| ECWA | post-entry clip／participation |

HCW 入場重開表親 → **SKIP**（`docs/HCW_ENTRY_COST_WALL_REOPEN_SKIP`）。

真屏密封成交帶 → `BLOCKED_SELF_HOSTED`。  
碼：`lib/a6port/execution_cost_wall_adaptive.py`
