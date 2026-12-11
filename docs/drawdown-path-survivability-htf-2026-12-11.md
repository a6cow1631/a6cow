# 回撤路徑存活 — drawdown-path-survivability-htf — 2026-12-11

整理時間：2026-12-11 23:36（香港時間 UTC+8）  
對齊：AC-448；上游 SURV 24／24 存活無抬邊  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**；禁假槓桿。

**族 `drawdown-path-survivability-htf`（碼 DPS）幾何 `NOT_ISOMORPHIC`。本機密封 24 情景：`PASS_PATH_NO_CLAIMABLE_LIFT` **22／24**（Shock40×MaxMddCap 2 格因 max_mdd≈0.407＞0.40 失敗）。唔升級 claimable。**

STATUS：`THICK_EDGE_DPSHTF_PASS_PATH_NO_CLAIMABLE_LIFT`  
Evidence：`research/evidence/thick_edge_drawdown_path_survivability_htf_2026_12_11/`  
Run：`python lib/a6research/scripts/run_drawdown_path_survivability_htf_v1.py`

---

## 一句人話

路徑指標（max MDD／TUW／復原中位）大多過閘；**唔 mint／唔抬可宣稱日率**。

---

## 成績

| 項 | 值 |
|---|---|
| 過閘／已掃／宣告 | **22／24／24** |
| 失敗格 | DPS-MaxMddCap-Shock40-PtisrcOnly／PlusHhsoBase |
| claimable_upgraded | false |
| claimable | **≈0.2782%/日** |

### 24 格軸

MetricFocus∈{MaxMddCap,TuWCap,RecoveryHalfLife} × Shock∈{Hist,20,30,40} × Subset∈{PtisrcOnly,PtisrcPlusHhsoBase}

## 下一最短

下一＝**EHL**（`edge-half-life-monitor-htf`）— 邊衰減診斷；唔 mint 日率。
