# 本機 EDSG 密封結果 — 2026-12-11

整理時間：2026-12-11 23:50（香港時間 UTC+8）  
Tracker：AC-448；父 AC-131  
Branch：`cursor/edsg-staleness-gate-screen-b52c`  
**ENABLE=false**；AllowSend=false；禁假槓桿；`success_claim*=false`。  
可宣稱維持 **PTISRC ≈0.2782%/日**；距 0.61% ≈ **2.20×**；本輪**唔抬可宣稱邊**。

---

## 一句人話

EDSG 24／24 過閘（半生期 WARN／SUPPRESS 可行動閘）；emit 日率≈0.2129%/日 ≪ claimable——**唔升級**。下一層＝PRBA。

---

## 成績板

| # | 碼 | 過閘／已掃 | 日率／備註 | 抬可宣稱邊 | 結果 |
|---:|---|---|---|---|---|
| 1 | EDSG | **24／24** | best emit≈0.2129%/日；suppress→0 | 否 | `EDSG_SEALED_NO_LIFT` |

證據：`research/evidence/thick_edge_edge_decay_staleness_gate_htf_2026_12_11/`

---

## 幾何（≠）

| 對照 | ≠ |
|---|---|
| EHL | 診斷鎖名；唔 mint |
| EDSG | 可行動 WARN／SUPPRESS |
| calendar-gate | SKIP；禁重開 THICK_EDGE_CALENDAR_PAUSE |

---

## 下一最短

1. 可宣稱仍 ≈0.2782%/日。  
2. 下一非同構層＝**PRBA**（`portfolio-risk-budget-allocator-htf`）— 濃度硬頂＋多樣性軟底；≠ ERS／RVB／OSSO。  
3. 禁：PAUSE 族；假槓桿；已耗盡族。
