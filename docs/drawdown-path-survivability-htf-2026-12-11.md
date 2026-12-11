# 回撤路徑存活 — drawdown-path-survivability-htf — 2026-12-11

整理時間：2026-12-11 16:40（香港時間 UTC+8）  
性質：**L2 設計＋trades 煙測**（雲端；**≠ 密封 24 情景格**）  
對齊：AC-440；「打唔死小強」  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 一句

**DPS＝喺峰值 MDD 之上加「沉水時間／復原半衰期」路徑指標；唔開新邊 σ。**

---

## 1）指標（紙上）

| 指標 | 含義 |
|---|---|
| max_mdd | 峰值回撤 |
| time_under_water_days | equity＜peak 日數 |
| longest_tuw_days | 最長連續沉水 |
| median_recovery_days | 回撤段復原日數中位 |
| deep／severe／hard days | MDD≥20%／30%／40% 日數 |

對齊 B4 SURV 縮放；正交 ERS。

---

## 2）雲端煙測

用已提交 `cand_ptisrc-*_trades.json` 走權益路徑 → 出 DPS 指標。  
**唔**當 24 格密封屏；正式 24 情景書 → `BLOCKED_SELF_HOSTED`。

---

## 3）紅線

ENABLE=false；禁日率 mint；禁重開 PAUSE；禁放寬閘。
