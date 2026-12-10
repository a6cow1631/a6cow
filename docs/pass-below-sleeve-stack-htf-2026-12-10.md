# 百倍所需厚邊搜尋 — pass-below-sleeve-stack-htf — 2026-12-10

整理時間：2026-12-10 23:45（香港時間 UTC+8）  
Tracker：**AC-264**（父 **AC-131**）  
誰做：本機工人 `bc-ffe06d37-04b2-5d9c-b875-9fc61435518f` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**CROSS_RESIDUAL_ISO_PAUSE**（禁再開同構 cross-* 殘差微變，含 cross-rank）；日曆／session-range／bar／meanrev／開盤缺口／MP／BAR_OHLC／CALENDAR_OPEN_LIQ 暫停維持；唔重開單袖 PASS_BELOW 族作微變。  
※ 族名鎖定 **`pass-below-sleeve-stack-htf`** — 把研究線已 IS-stable 但 `PASS_BELOW_0P61` 嘅袖做**多袖組合 × session 順序風險疊加**（可含凍核 W33）；**≠** 再開單一 cross-residual／cross-rank；**≠** 假槓桿放大 risk_frac；**≠** 放寬閘。  
期望≠保證。

能力對齊：四位→五位→六位；24h 專家；$10k→$20–30萬／VPS三年；未過閘唔報已成。

上游：cross-idio 0／24（≈0.031%/日）＋ **CROSS_RESIDUAL_ISO_PAUSE** → 本機制層。

---

## 一句

**族 `pass-below-sleeve-stack-htf`（9 袖真 bar 重跑＋cross-beta 密封補位；Asia 00–07／London 07–13／NY 13–21 UTC 非重疊 session token；每 session 1% 風險令牌、撞車取宣告優先序；cost×1.5；oil_mass=0）主測 session_order OOS 日率代理≈0.232%/日（≈W33 嘅 2.7×）仍 ≪0.61%（差約 2.63×）。EQW 併發≈0.058%/日；naive Σ solo UB≈0.453%/日（非宣稱）；W33+session 組合代理≈0.317%/日。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`PASS_BELOW_0P61`。※ 下一＝`regime-vol-budget-htf`（制度條件波動預算／跨市風險平價；≠ cross-residual iso；≠ paused）。**

---

## 0）紅線自檢

| # | 紅線 | 本輪 |
|---|---|---|
| R1 | ENABLE／AllowSend=false | **守** |
| R2 | 生產 8% 不改 | **守** |
| R3 | oil_mass=0 | **守** |
| R4 | cost×1.5 主報 | **守** |
| R5 | 唔放寬 e_is／is_ratio／oos_keep／n_is | **守**（重用已過閘袖；唔放寬單袖閘） |
| R6 | 超短 HFT 暫停 | **守** |
| R7 | 禁假槓桿／VS&lt;1 湊日率 | **守**（session token＝時間多工 1%／窗；naive Σ 只作 UB） |
| R8 | 未實測唔報 `success_claim_3y_100x` | **守**（false） |
| R9–R12 | 日曆／session-range／bar／meanrev 暫停 | **守** |
| R13+ | **CROSS_RESIDUAL_ISO_PAUSE**（含禁 cross-rank）；唔重開單袖 PASS_BELOW 微變 | **守** |
| 能力 | 四位→五位→六位；$10k→$20–30萬 | **對齊**（未達標） |

---

## 1）已耗盡／暫停（本輪唔重開）

上游至 cross-idio 全表維持；**CROSS_RESIDUAL_ISO_PAUSE**；單袖 PASS_BELOW 只作凍核疊加原料、唔再開參數微變。

| 族／實驗 | 狀態 |
|---|---|
| cross-idio／dispersion／corr／vol／beta／risk-on-off／basis | **PAUSE／EXHAUSTED／PASS_BELOW**（唔重開 iso） |
| holding-cost-wall／bracketed／OTF／VI／excess／UA／ovn／AR／SMT | **PASS_BELOW_0P61**（本輪只疊加） |
| **本輪** `pass-below-sleeve-stack-htf` | **`PASS_BELOW_0P61`**（有抬升仍遠低 0.61%） |

---

## 2）機制（跑前鎖）

凍核袖（最佳過閘格／族；session＋優先序跑前宣告）：

| session (UTC) | 優先序（細→優先） | 袖 |
|---|---|---|
| Asia 00–07 | ovn → unfinished | overnight-inventory；unfinished-auction |
| London 07–13 | brk → hcw → otf → excess → ar | bracketed；HCW；OTF；excess；acceptance |
| NY 13–21 | vi → cbs → smt | volume-imbalance；cross-beta；SMT |

每窗最多一枚 **1% 風險令牌**；窗內多袖開火 → 取最高優先；跨窗可順序疊加（一日最多 3 token）。Off-session 入場單丟棄。EQW 併發同 naive Σ 只作對照。

cross-beta：本機缺 USTEC M5 → **密封指標補位**（只入 naive UB；唔入 trade stack）。

---

## 3）宣告

10 凍核袖 × {solo／EQW／session_order／naive_UB／W33+session}；cost×1.5；oil_mass=0；主成功口徑＝**session_order OOS ≥ 0.61%/日**。

---

## 4）結果（cost×1.5）

| 方案 | OOS 日率代理 | 相對 0.61% | 備註 |
|---|---:|---:|---|
| **session_order（主）** | **0.2323%/日** | **差 ≈2.63×** | IS≈0.208%/日；active≈79% 日 |
| EQW concurrent | 0.0582%/日 | ≈10.5× | 1/N 併發；誠實低 |
| naive Σ solo UB | 0.4529%/日 | ≈1.35× | **非宣稱**；假設零重疊 |
| W33 + session | 0.3169%/日 | ≈1.93× | 組合代理；可能相關重疊 |
| 單袖最佳（brk） | ≈0.071%/日 | ≈8.6× | 對照 |

結構觀察：多袖入場鐘點偏 Asia（HCW／VI 尤甚）；session 過濾丟棄 off-session≈1427 單；窗內撞車日≈113。疊加仍把日率抬到 W33 嘅 ~2.7×，但幾何上未到 0.61%。

`success_claim_3y_100x=false`。

---

## 5）判定

主測 **session_order ≪ 0.61%** → **`PASS_BELOW_0P61`**。  
唔加假槓桿／放寬／重開 cross-rank／iso residual。  
多袖 session 順序有真實抬升但仍差約 **2.63×** → 換下一最短非同構機制層。

---

## 6）證據

- Repo：`research/evidence/thick_edge_pass_below_sleeve_stack_htf_2026_12_10/`
- 模組：`lib/a6research/pass_below_sleeve_stack_htf_v1.py`
- Runner：`lib/a6research/scripts/run_pass_below_sleeve_stack_htf_v1.py`
- 分支：`cursor/pass-below-sleeve-stack-htf-518f` @ `C:\workspace\a6cow`
- 全文：`docs/pass-below-sleeve-stack-htf-2026-12-10.md`

---

## 7）下一族

**`regime-vol-budget-htf`** — 制度／波動條件下嘅跨市風險預算／風險平價（**非** cross-residual iso；**非** cross-rank；**非** session-range／bar geom／paused）。ENABLE=false；唔問用戶。

---

## 8）能力對齊一句

@$10k／session_order≈0.232%/日 → 期望日利約 **$23**；三年複利遠低 $20–30萬目標帶；要 0.61%/日仍差約 **2.63×** 邊。未 ENABLE。
