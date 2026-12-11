# 本機 PRBA 密封結果 — 2026-12-11

整理時間：2026-12-11 23:55（香港時間 UTC+8）  
Tracker：AC-448；父 AC-131  
Branch：`cursor/prba-risk-budget-screen-b52c`  
**ENABLE=false**；AllowSend=false；禁假槓桿；`success_claim*=false`。  
可宣稱維持 **PTISRC ≈0.2782%/日**；距 0.61% ≈ **2.20×**；本輪**唔抬可宣稱邊**。

---

## 一句人話

PRBA 24／24 過閘（濃度硬頂＋多樣性軟底）；日率 proxy≈0.1582%/日 ≪ claimable——**唔升級**。下一層＝CEBT。

---

## 成績板

| # | 碼 | 過閘／已掃 | 日率／備註 | 抬可宣稱邊 | 結果 |
|---:|---|---|---|---|---|
| 1 | PRBA | **24／24** | best≈0.1582%/日 | 否 | `PRBA_SEALED_NO_LIFT` |

證據：`research/evidence/thick_edge_portfolio_risk_budget_allocator_htf_2026_12_11/`

---

## 幾何（≠）

| 對照 | ≠ |
|---|---|
| ERS | 單帳戶 risk_fraction 旋鈕 |
| RVB | bar／regime ATR 再權 |
| OSSO | corr keep／drop |
| PRBA | risk_budget$ 濃度／多樣性 |

---

## 下一最短

1. 可宣稱仍 ≈0.2782%/日。  
2. 下一非同構層＝**CEBT**（`cockroach-equity-band-transition-s0-s1-htf`）— S0↔S1 滯後；≠ 1k ERS 階梯。  
3. 禁：PAUSE 族；假槓桿；已耗盡族。
