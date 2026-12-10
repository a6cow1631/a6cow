# 百倍所需厚邊搜尋 — regime-vol-budget-htf — 2026-12-10

整理時間：2026-12-10 23:25（香港時間 UTC+8）  
Tracker：**AC-265**（父 **AC-131**）  
誰做：本機工人 `bc-df5440a7-f83b-5177-b4cb-cc5eb25e2a93` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**CROSS_RESIDUAL_ISO_PAUSE**；日曆／session-range／bar／meanrev／開盤缺口／MP／BAR_OHLC／CALENDAR_OPEN_LIQ 暫停維持；唔重開單袖 PASS_BELOW 微變。  
※ 族名鎖定 **`regime-vol-budget-htf`** — 在過閘袖疊加（sleeve-stack）之上，按 **波動／regime** 做風險預算分配（inv-vol／ATR%ile tilt）；**≠** cross-residual iso；**≠** 假槓桿把閒置 session 令牌灌進活躍窗抬均部署風險當達標；**≠** 放寬閘。  
期望≠保證。

能力對齊：四位→五位→六位；24h 專家；$10k→$20–30萬／VPS三年；未過閘唔報已成。

上游：pass-below-sleeve-stack session_order OOS ≈**0.232%/日**（差約 2.63× 至 0.61%）→ 本機制層。

---

## 一句

**族 `regime-vol-budget-htf`（重用 9 袖 sleeve-stack 真 bar 交易簿＋D1 ATR(14) regime；cost×1.5；oil_mass=0）可宣稱主測 `low_vol_tilt_renorm` OOS≈0.234%/日（相對上游僅 +0.7%，差約 2.61× 至 0.61%）。inv-vol 平價略差；披露-only 回收閒置令牌 UB≈0.528%/日仍 ≪0.61% 且抬均部署風險→非宣稱。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`PASS_BELOW_0P61`。※ 下一＝`orthogonal-edge-sleeve-htf`（搵與現簿低相關嘅新過閘袖抬可疊加 UB；≠ paused／iso／假槓桿）。**

---

## 0）紅線自檢

| # | 紅線 | 本輪 |
|---|---|---|
| R1 | ENABLE／AllowSend=false | **守** |
| R2 | 生產 8% 不改 | **守** |
| R3 | oil_mass=0 | **守** |
| R4 | cost×1.5 主報 | **守**（重用已×1.5 交易簿） |
| R5 | 唔放寬 e_is／is_ratio／oos_keep／n_is | **守** |
| R6 | 超短 HFT 暫停 | **守** |
| R7 | 禁假槓桿／VS&lt;1 湊日率 | **守**（回收方案剔出可宣稱集） |
| R8 | 未實測唔報 `success_claim_3y_100x` | **守**（false） |
| R9–R12 | 日曆／session-range／bar／meanrev 暫停 | **守** |
| R13+ | **CROSS_RESIDUAL_ISO_PAUSE**；唔重開單袖微變 | **守** |
| 能力 | 四位→五位→六位；$10k→$20–30萬 | **對齊**（未達標） |

---

## 1）已耗盡／暫停（本輪唔重開）

上游至 sleeve-stack 全表維持；**CROSS_RESIDUAL_ISO_PAUSE**；單袖只作凍核疊加原料。

| 族／實驗 | 狀態 |
|---|---|
| cross-* residual iso 族 | **PAUSE** |
| pass-below-sleeve-stack-htf | **PASS_BELOW_0P61**（≈0.232%/日） |
| **本輪** `regime-vol-budget-htf` | **`PASS_BELOW_0P61`**（≈0.234%/日；無實質抬升） |

---

## 2）機制（跑前鎖）

重用 `thick_edge_pass_below_sleeve_stack_htf_2026_12_10` 九袖交易簿（Asia／London／NY session-order 骨架）。  
每符號 D1 ATR(14)；入場日前一日 ATR 對過去 60 日百分位（排除信號日）。

| 方案 | 規則 | 可宣稱？ |
|---|---|---|
| session_order_baseline | 每活躍 session 1% 令牌（上游對照） | 是 |
| inv_vol_parity_renorm | 權重∝1/σ，再 cap 每窗≤1 | 是 |
| low_vol_tilt_renorm | 低波 1.35／中 1／高 0.65，renorm＋cap≤1 | 是 |
| unused_recycle_cap3 | 閒置窗預算灌入活躍窗，日 Σw→滿 3 | **否**（披露 UB） |
| combo_tilt_recycle | tilt×recycle | **否**（披露 UB） |
| w33_plus_best_rvb | W33＋最佳可宣稱 | **否**（組合代理） |

可宣稱條件：每 session 權重≤1 且 mean active scale≤1（時間多工 1%／窗）。  
回收閒置令牌會把日均部署風險由 ~1.11 抬到 ~2.37 → 視作假槓桿類通脹，只披露。

---

## 3）宣告

主成功口徑＝**可宣稱方案** OOS 日率代理 ≥ 0.61%/日。  
目標對齊：@$10k 三年 → $20–30萬帶需約 0.61%/日；四→五→六位能力。

---

## 4）結果（cost×1.5）

| 方案 | OOS 日率代理 | 相對 0.61% | 可宣稱 |
|---|---:|---:|---|
| **low_vol_tilt_renorm（主）** | **0.2338%/日** | **差 ≈2.61×** | 是 |
| session_order_baseline | 0.2323%/日 | ≈2.63× | 是（=上游） |
| inv_vol_parity_renorm | 0.2106%/日 | ≈2.90× | 是 |
| unused_recycle_cap3 | 0.5278%/日 | ≈1.16× | **否** |
| combo_tilt_recycle | 0.5278%/日 | ≈1.16× | **否** |
| W33＋best claimable | 0.3184%/日 | ≈1.92× | **否** |
| 上游 naive Σ solo UB | 0.4529%/日 | ≈1.35× | **否** |

結構觀察：誠實波動預算幾乎唔抬邊（低波傾斜只 +0.7%）；多數袖係 XAU，跨市 inv-vol 差別細。即使披露回收 UB（≈0.53%）仍低於 0.61%，顯示喺現有 PASS_BELOW 袖簿＋3% 日風險封套內，幾何上難達標。

`success_claim_3y_100x=false`。

---

## 5）判定

主測 **可宣稱 best ≪ 0.61%** → **`PASS_BELOW_0P61`**。  
唔把回收方案當達標；唔放寬／唔重開 paused／iso。  
分配現有邊嘅路徑（session 疊加＋vol 預算）已耗盡抬升 → 換下一最短非同構層：**擴正交過閘袖**。

---

## 6）證據

- Repo：`research/evidence/thick_edge_regime_vol_budget_htf_2026_12_10/`
- 模組：`lib/a6research/regime_vol_budget_htf_v1.py`
- Runner：`lib/a6research/scripts/run_regime_vol_budget_htf_v1.py`
- 上游證據：`research/evidence/thick_edge_pass_below_sleeve_stack_htf_2026_12_10/`
- 分支：`cursor/regime-vol-budget-htf-2a93` @ `C:\workspace\a6cow`
- 全文：`docs/regime-vol-budget-htf-2026-12-10.md`（repo）

---

## 7）下一族

**`orthogonal-edge-sleeve-htf`** — 搜尋／納入與現有 PASS_BELOW 袖簿**低相關**嘅新 IS-stable 機制袖，抬高可疊加日率 UB（**≠** cross-residual iso；**≠** paused 日曆／bar／session-range；**≠** 假槓桿；**≠** 放寬閘）。ENABLE=false；唔問用戶。

---

## 8）能力對齊一句

@$10k／可宣稱最佳≈0.234%/日 → 期望日利約 **$23**；三年複利遠低 $20–30萬目標帶；要 0.61%/日仍差約 **2.61×** 邊。未 ENABLE。
