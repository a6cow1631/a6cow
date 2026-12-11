# Kill-switch 階梯 dry-run — kill-switch-ladder-dryrun-htf — 2026-12-11

整理時間：2026-12-11 17:00（香港時間 UTC+8）  
性質：**L4 設計＋scaffold**（雲端；**未跑 24 格**）  
對齊：AC-443；父 AC-131  
**ENABLE=false**；閘唔放寬；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 一句

**KSLD＝運維停機階梯 WARN→FREEZE_NEW→FLATTEN_PAPER→HARD_HALT（黏性升級；要 clear 先降）；唔改 ERS scale、唔 mint 日率。**

---

## 0）點解唔同構

| 對照 | 點解 ≠ |
|---|---|
| ERS／hub DD ladder | DD＝degrade risk_budget$ scale；KSLD＝ops halt intents |
| CEBT | CEBT＝S0↔S1 權益帶；KSLD＝severity 停機 |
| EDSG | EDSG＝邊陳舊壓 emit；KSLD＝kill ladder |

---

## 1）鎖死契約

| 項 | 值 |
|---|---|
| 族 | `kill-switch-ladder-dryrun-htf`（碼 **KSLD**） |
| sticky_escalate | true |
| OrderSend／ENABLE | **永遠 false** |
| 真屏 | 真運維 severity → `BLOCKED_SELF_HOSTED` |

## 2）紅線

ENABLE=false；唔假跑；唔把 DD ladder 當 kill；success_claim*=false。
