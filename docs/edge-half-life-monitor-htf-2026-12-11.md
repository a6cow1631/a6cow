# 邊衰減半生期監測 — edge-half-life-monitor-htf — 2026-12-11

整理時間：2026-12-11 23:37（香港時間 UTC+8）  
對齊：AC-448；上游 SURV／DPS 存活層無抬邊  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**；**禁**把半生期 mint 日率。

**族 `edge-half-life-monitor-htf`（碼 EHL）幾何 `NOT_ISOMORPHIC`。本機密封 24 格診斷：`PASS_DIAGNOSTIC_NO_CLAIMABLE_LIFT` **24／24**。唔升級 claimable。**

STATUS：`THICK_EDGE_EHLHTF_PASS_DIAGNOSTIC_NO_CLAIMABLE_LIFT`  
Evidence：`research/evidence/thick_edge_edge_half_life_monitor_htf_2026_12_11/`  
Run：`python lib/a6research/scripts/run_edge_half_life_monitor_htf_v1.py`

---

## 成績

| 項 | 值 |
|---|---|
| 過閘／已掃 | **24／24** |
| claimable_upgraded | false |
| claimable | **≈0.2782%/日** |

軸：window∈{20,40,60,80} × model∈{ExpDecay,LinearSlope,SignPersist} × subset∈{PtisrcOnly,PtisrcPlusHhsoBase}

## 下一最短

下一＝**ECWA**（`execution-cost-wall-adaptive-htf`）— 自適應成本牆；≠ HCW 入場；≠ HHSO 持倉期。
