# 組合風險預算分配 — portfolio-risk-budget-allocator-htf — 2026-12-11

整理時間：2026-12-11 16:50（香港時間 UTC+8）  
性質：**L3 設計＋scaffold**（雲端；**未跑 24 格**）  
對齊：AC-441；父 AC-131  
**ENABLE=false**；閘唔放寬；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 一句

**PRBA＝喺固定 portfolio risk_budget$ 上做濃度硬頂＋多樣性軟底分配；唔 mint 日率、唔當 ERS scale 做日％。**

---

## 0）點解唔同構／唔重開 PAUSE

| 對照 | 點解 ≠ |
|---|---|
| ERS | ERS＝單帳戶 risk_fraction×equity×scale；PRBA＝跨袖預算$切割 |
| RVB | RVB 要 bar／ATR regime；PRBA 係非 bar 硬頂／軟底 |
| OSSO | OSSO＝corr 閘 keep／drop；PRBA＝濃度／多樣性 |
| PAUSE 微結構 | 唔產新 σ |

---

## 1）鎖死契約

| 項 | 值 |
|---|---|
| 族 | `portfolio-risk-budget-allocator-htf`（碼 **PRBA**） |
| max_sleeve_share | 0.50 |
| min_sleeve_share | 0.10（n≥2） |
| 日率宣稱 | **只**保留 PTISRC；禁 stacked_day_rate_claim |
| 真屏 | 多 passer 密封書 → `BLOCKED_SELF_HOSTED` |

---

## 2）雲端已做

- `lib/a6port/portfolio_risk_budget_allocator.py`
- Evidence：`research/evidence/portfolio_risk_budget_allocator_2026_12_11/`
- 單元測：濃度硬頂；拒日率宣稱

## 3）紅線

ENABLE=false；唔假跑；唔放寬閘；雙軌日率唔相加；success_claim*=false。
