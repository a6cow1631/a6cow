# 百倍所需厚邊搜尋 — orthogonal-edge-sleeve-htf — 2026-12-10

整理時間：2026-12-10 23:40（香港時間 UTC+8）  
Tracker：**AC-266**（父 **AC-131**）  
誰做：本機工人 `bc-9b137d99-5141-59b5-a4ce-36f89edd22d0` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**CROSS_RESIDUAL_ISO_PAUSE**；日曆／session-range／bar／meanrev-stat／開盤缺口／MP／BAR_OHLC／CALENDAR_OPEN_LIQ 暫停維持；唔重開單袖 PASS_BELOW 微變。  
※ 族名鎖定 **`orthogonal-edge-sleeve-htf`** — 搜尋／納入與現有 sleeve-stack 內袖**低相關**、已 IS-stable 嘅新過閘袖，再測疊加 session_order 合成日率；**≠** cross-residual iso；**≠** paused 族重開；**≠** 假槓桿；**≠** 放寬閘。  
期望≠保證。

能力對齊：四位→五位→六位；24h 專家；$10k→$20–30萬／VPS三年；未過閘唔報已成。

上游：regime-vol-budget 可宣稱 ≈**0.234%/日**（差約 2.61× 至 0.61%）→ 本機制層。

---

## 一句

**族 `orthogonal-edge-sleeve-htf`（候選＝未入 stack 嘅 PASS_BELOW 凍核 FVG／pair-spread／IFVG；|ρ|≤0.45 對 base session_order；cost×1.5；oil_mass=0）准入 2／3（FVG |ρ|≈0.035；pair-spread |ρ|≈0.022；IFVG 因重跑 e_is＜0.03 拒）。主測 base＋准入 session_order OOS≈0.239%/日（相對 base 僅 +0.0067pp；差約 2.56× 至 0.61%）。naive Σ UB≈0.481%/日（非宣稱）。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`PASS_BELOW_0P61`。※ 下一＝`realized-skew-fade-htf`（極端已實現偏度後淡化；≠ paused／iso／假槓桿）。**

---

## 0）紅線自檢

| # | 紅線 | 本輪 |
|---|---|---|
| R1 | ENABLE／AllowSend=false | **守** |
| R2 | 生產 8% 不改 | **守** |
| R3 | oil_mass=0 | **守** |
| R4 | cost×1.5 主報 | **守** |
| R5 | 唔放寬 e_is／is_ratio／oos_keep／n_is | **守**（IFVG 重跑 e_is＜0.03 → 拒） |
| R6 | 超短 HFT 暫停 | **守** |
| R7 | 禁假槓桿／VS&lt;1 湊日率 | **守**（session token 1%／窗） |
| R8 | 未實測唔報 `success_claim_3y_100x` | **守**（false） |
| R9–R12 | 日曆／session-range／bar／meanrev-stat 暫停 | **守**（唔納 asia-range／VR 等 paused） |
| R13+ | **CROSS_RESIDUAL_ISO_PAUSE**；唔重開單袖微變 | **守**（只納已密封 PASS_BELOW 凍核） |
| 能力 | 四位→五位→六位；$10k→$20–30萬 | **對齊**（未達標） |

---

## 1）已耗盡／暫停（本輪唔重開）

上游至 regime-vol-budget 全表維持；**CROSS_RESIDUAL_ISO_PAUSE**；paused 族唔重開。

| 族／實驗 | 狀態 |
|---|---|
| cross-* residual iso 族 | **PAUSE** |
| pass-below-sleeve-stack-htf | **PASS_BELOW_0P61**（≈0.232%/日） |
| regime-vol-budget-htf | **PASS_BELOW_0P61**（≈0.234%/日） |
| **本輪** `orthogonal-edge-sleeve-htf` | **`PASS_BELOW_0P61`**（≈0.239%/日；抬升極薄） |

---

## 2）機制（跑前鎖）

Base＝sleeve-stack 九袖真 bar 交易簿（Asia／London／NY session-order）。  
候選（未入 stack 嘅已 IS-stable PASS_BELOW 凍核）：

| 袖 | 凍核格 | session | 優先序 | 密封日率 |
|---|---|---|---:|---:|
| fvg-imbalance-fill | EURUSD H1 FillShort | London | 5 | ≈0.082%/日 |
| pair-spread-zscore | XAG→XAU H1 L144 | London | 35 | ≈0.031%/日 |
| inversion-fvg | XAGUSD H1 InvBoth | NY | 40 | ≈0.014%/日 |

准入閘（跑前鎖）：`|Pearson ρ(daily R vs base session_order)| ≤ 0.45` ∧ 重跑 `n_is≥100` ∧ `e_is≥0.03` ∧ OOS 日率代理＞0。  
pair-spread ≠ MEANREV_STAT_PAUSE（該暫停＝ADF／Hurst／VR／KPSS／HL 微變層）。

---

## 3）宣告

主成功口徑＝**base＋准入袖** session_order OOS 日率代理 ≥ 0.61%/日。  
目標對齊：@$10k 三年 → $20–30萬帶需約 0.61%/日；四→五→六位能力。

---

## 4）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| base session_order OOS | 0.2323%/日 |
| **ortho session_order（主）** | **0.2390%/日** |
| 相對 base 抬升 | +0.0067pp（≈+2.9%） |
| 相對 0.61% | **差 ≈2.56×** |
| EQW 併發 | 0.0592%/日 |
| naive Σ solo UB | 0.4811%/日（**非宣稱**） |
| 強制納入全部候選（披露） | 0.2500%/日（IFVG 未過 e_is；非宣稱） |
| W33＋ortho session | 0.3236%/日（組合代理；非宣稱） |

相關／准入：

| 候選 | \|ρ\| | 重跑 OOS 代理 | 判定 |
|---|---:|---:|---|
| fvg-imbalance-fill | 0.035 | 0.0551%/日 | **ADMIT** |
| pair-spread-zscore | 0.022 | 0.0325%/日 | **ADMIT** |
| inversion-fvg | 0.012 | 0.0034%/日 | **REJECT**（e_is＜0.03） |

結構觀察：兩袖極低相關且真有邊，但 session 撞車／off-session 丟棄令疊加抬升極薄（FVG 雖優先序高，多數日子仍被既有 London 袖佔用或自身 off-session）。naive UB≈0.48% 仍 ≪0.61% → 喺現有 PASS_BELOW 凍核池內幾何上難達標。

`success_claim_3y_100x=false`。

---

## 5）判定

主測 **ortho session_order ≪ 0.61%** → **`PASS_BELOW_0P61`**。  
唔加假槓桿／放寬／重開 paused／iso。  
正交准入有真實但極薄抬升（差由 2.61× → 2.56×）→ 換下一最短非同構層。

---

## 6）證據

- Repo：`research/evidence/thick_edge_orthogonal_edge_sleeve_htf_2026_12_10/`
- 模組：`lib/a6research/orthogonal_edge_sleeve_htf_v1.py`
- Runner：`lib/a6research/scripts/run_orthogonal_edge_sleeve_htf_v1.py`
- 候選原料：`fvg_imbalance_fill_htf_*`／`pair_spread_zscore_meanrev_*`／`inversion_fvg_htf_*`
- 上游 stack：`research/evidence/thick_edge_pass_below_sleeve_stack_htf_2026_12_10/`
- 分支：`cursor/orthogonal-edge-sleeve-htf-22d0` @ `C:\workspace\a6cow`
- 全文：`docs/orthogonal-edge-sleeve-htf-2026-12-10.md`（repo）

---

## 7）下一族

**`realized-skew-fade-htf`** — 極端已實現多日回報偏度後淡化（**≠** cross-residual iso；**≠** paused meanrev-stat ADF／Hurst／VR／KPSS；**≠** 日曆／bar／session-range；**≠** 假槓桿；**≠** 放寬閘）。ENABLE=false；唔問用戶。

---

## 8）能力對齊一句

@$10k／ortho≈0.239%/日 → 期望日利約 **$24**；三年複利遠低 $20–30萬目標帶；要 0.61%/日仍差約 **2.56×** 邊。未 ENABLE。
