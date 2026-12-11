# 持倉期／成本牆疊優 — holding-horizon-cost-wall-stack-opt — 2026-12-11

整理時間：2026-12-11 23:30（香港時間 UTC+8）  
對齊：AC-430／PR#350；上游 MLPTIS 密封 0／24；可宣稱 PTISRC ≈0.2782%/日  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ 重開 `holding-cost-wall-htf` 入場微變**。

**族 `holding-horizon-cost-wall-stack-opt`（碼 HHSO）幾何 `NOT_ISOMORPHIC`。本機密封真屏：`PASS_BELOW_0P61` 3／24（全係 XAUUSD H1 三個持倉期模式）。未達 0.61%。OSSO 表親相關閘（ρ≈0.81–0.94）只留 1 袖 → **唔升級 claimable**（禁假槓桿）。可宣稱維持 PTISRC ≈0.2782%/日。距 0.61% ≈ 2.20×。**

STATUS：`THICK_EDGE_HHSOHTF_PASS_BELOW_0P61`  
Evidence：`research/evidence/thick_edge_holding_horizon_cost_wall_stack_opt_htf_2026_12_11/`  
Run：`python lib/a6research/scripts/run_holding_horizon_cost_wall_stack_opt_htf_v1.py`

---

## 一句人話

全屏已接線並真跑 24 格：**3 過閘（XAUUSD H1 Tight/Base/Wide）**；未達 0.61%；三模式表親高相關 → OSSO 只留 Base → **唔抬可宣稱日率**。

---

## 成績（嚴格閘）

| 項 | 值 |
|---|---|
| 過閘／已掃／宣告 | **3／24／24** |
| 過閘線 | XAUUSD-HHSO-H1-HhsoTight／Base／Wide |
| 最佳 solo proxy | ≈0.0494%/日（HhsoBase） |
| 未閘 stack primary（3 准入） | ≈0.2987%/日（ortho+3；**僅披露**） |
| OSSO 表親閘後 kept | **1**（HhsoBase）；drop Tight／Wide |
| claimable | **維持 PTISRC ≈0.2782%/日（唔升級）** |
| screen_ran | true |
| ENABLE／AllowSend | false |

### 點解唔升級 claimable

三個過閘線係同一 PTISRC 入場臂嘅 TS 表親（ρ 0.81–0.94 ≫ corr_max 0.45）。未做 OSSO 就准入 3 條會假抬 session_order。OSSO 閘後只剩 1 袖，solo ≪ claimable → **lift 對可宣稱路徑＝0**。

---

## 設計（第一性原理）

| 項 | 鎖死 |
|---|---|
| 輸入 | PTISRC `PtisrcFade` 入場；只疊優 `time_stop` |
| 模式 | `HhsoTight`（×0.5）／`HhsoBase`／`HhsoWide`（×1.5） |
| 基準鐘 | H1 TS=48；H4 TS=18 |
| 24 格 | 4 市 × H1／H4 × 3 模式；a priori |
| 閘 | 同 IS-stable；cost×1.5；oil_mass=0；唔放寬 |

## 紅線

ENABLE=false；禁假跑；禁重開 HCW 入場；禁把表親多重准入當抬邊；可宣稱維持 ≈0.2782%/日。

## 下一最短

1. 可宣稱仍 ≈0.2782%/日。  
2. 下一非同構層＝**OSSO**（`orthogonal-sleeve-stack-optimizer-htf`）— 已對 HHSO 過閘線跑表親閘證據。  
3. OSSO 之後厚邊日率仍要另機制（SURV／非 σ×r）；禁再開 CTC/OTC/CTO OHLC 微變；禁 PAUSE 族。
