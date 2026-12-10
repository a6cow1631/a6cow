# 百倍所需厚邊搜尋 — month-open-liquidity-htf — 2026-12-10

整理時間：2026-12-10 22:40（香港時間 UTC+8）  
Tracker：**AC-255**（父 **AC-131**）  
誰做：本機工人 `bc-677a9192-203a-593f-9b07-bc121398715a` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**日曆暫停**；**session-range 暫停**；**bar-pattern 暫停**；**meanrev-stat 暫停**；**開盤缺口族暫停**；**MP_DAYTYPE_PAUSE**；**BAR_OHLC_GEOM_PAUSE**；upstream PASS_BELOW／耗盡族唔重開。  
※ 族名鎖定 **`month-open-liquidity-htf`** — **月初流動性**：UTC 日曆月邊界後首 `MOL_BARS`（H1=8／H4=2）厚流動性窗；`mol_open`＝首根 month-open open；`liq_atr=(H−L)/ATR`；`quiet_med`＝mid-London mid-month DOM∈{10..20}×H1∈{10..13}／H4∈{8} rolling median；`liq_x=liq_atr/quiet_med`；`imp=(C−mol_open)/ATR`；`liq_x≥LIQ_HI=0.60`∧`|imp|≥IMP_HI=0.65`×MolMin → 鎖 dir＋imp_ref → **MolClear＝imp 再擴 ≥EXT_IMP=0.25**／**MolFail＝|imp|≤IMP_FAIL=0.15 崩潰反向**／**MolBoth**（Clear 優先）；每曆月最多一單；**≠ OPENING_GAP／NMOG 缺口填補**；**≠ THICK_EDGE_CALENDAR_PAUSE 月換季節微變**；**≠ week-open 週末空洞**；**≠ london-fix {15,16}**；**≠ asia-london {6,7,8,9}**；**≠ event／overlap／rollover／SESSION_RANGE／HCW／BAR_OHLC／paused**。  
期望≠保證。

能力對齊：四位→五位→六位；24h 專家；$10k→$20–30萬／VPS三年；未過閘唔報已成。

上游：week-open-liquidity 0／24 → `FAMILY_EXHAUSTED`（近失≈0.021%/日）→ 本族。

---

## 一句

**族 `month-open-liquidity-htf`（UTC 月邊界 → 首 MOL_BARS；liq_x≥0.60 ∧ |imp|≥0.65 ×MolMin → MolClear／MolFail／MolBoth；H1 Bars=8 Min=1 Look=24；H4 Bars=2 Min=1 Look=12；中低頻月事件；≠ OPENING_GAP／NMOG／CALENDAR_PAUSE／week-open／london-fix／asia-london／rollover／event／overlap／session-range／HCW／bar OHLC／paused；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。主因失敗標籤＝n_is=24＋e_is_nonpos=21＋e_oos_nonpos=19。近失正 OOS 代理≈0.0402%/日（EURUSD H1 MolClear；n_is=3；e_is＜0；唔准入）≪0.61%。結構最近閘＝XAUUSD H1 MolClear（n_is=5；雙正 e；只差 n_is＋is_ratio；代理≈0.0167%/日；唔准入）。H4 多數餓死／極稀。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`quarter-open-liquidity-htf`（季初流動性；≠ month-open／week-open／london-fix／asia-london／rollover／event／overlap／SESSION_RANGE／HCW／BAR_OHLC／OPENING_GAP／CALENDAR_PAUSE／paused）。**

---

## 0）紅線自檢

| # | 紅線 | 本輪 |
|---|---|---|
| R1 | ENABLE／AllowSend=false | **守** |
| R2 | 生產 8% 不改 | **守** |
| R3 | oil_mass=0 | **守**（油三＋USDCAD 排除） |
| R4 | cost×1.5 主報 | **守** |
| R5 | 唔放寬 e_is／is_ratio／oos_keep／n_is | **守** |
| R6 | 超短 HFT 暫停 | **守** |
| R7 | 禁假槓桿／VS&lt;1 湊日率 | **守** |
| R8 | 未實測唔報 `success_claim_3y_100x` | **守**（false） |
| R9–R12 | 日曆／session-range／bar／meanrev-stat 暫停 | **守** |
| R13+ | **BAR_OHLC_GEOM_PAUSE**；**OPENING_GAP_PAUSE**；禁重開耗盡／PASS_BELOW／HCW／session-overlap／event／rollover／asia-london／london-fix／week-open | **守** |
| 能力 | 四位→五位→六位；24h 專家；$10k→$20–30萬 | **對齊**（0 過閘；唔報達標） |

---

## 1）已耗盡／暫停（本輪唔重開）

上游至 week-open 全表維持；**BAR_OHLC_GEOM_PAUSE**／**SESSION_RANGE_PAUSE**／**OPENING_GAP_PAUSE**／**THICK_EDGE_CALENDAR_PAUSE** 維持。

| 族／實驗 | 狀態 |
|---|---|
| 上游至 path／CLV／BD／WA／OL／SB／RR | **BAR_OHLC_GEOM_PAUSE**／各 `FAMILY_EXHAUSTED` |
| holding-cost-wall | **1／24 → `PASS_BELOW_0P61`**（唔重開） |
| session-overlap／event-window／rollover／asia-london／london-fix／week-open | **各 0／24 → `FAMILY_EXHAUSTED`**（唔重開） |
| 開盤缺口族／session-range／bar／meanrev／MP 日型／日曆季節 | **各暫停維持** |
| acceptance-rejection 等 PASS_BELOW | **唔重開** |
| **本輪** `month-open-liquidity-htf` | **0／24 → `FAMILY_EXHAUSTED`** |

---

## 2）機制（跑前鎖）

月初＝UTC 日曆月 (Y,M) 翻轉後首段厚流動性窗；量厚度＋相對月初價衝動，**唔**用缺口區填補／收復（≠ NMOG／OPENING_GAP），**唔**用月換／星期／假日季節報酬微變（≠ CALENDAR_PAUSE），**唔**用週末空洞（≠ week-open）。  
Quiet＝mid-London mid-month DOM∈{10..20} 對照。  
結構校準：EURUSD H1 month-open vs mid-month quiet liq_x p50≈0.59、|imp| p50≈0.67；**LIQ_HI=0.60**∧**IMP_HI=0.65**∧**MolMin=1** → arms_at_min≈21（月事件中低頻；p85 會餓死≈8）。非 OOS 調。

---

## 3）宣告

4 市 × {H1,H4} × {MolFail,MolClear,MolBoth}＝**24**；cost×1.5；oil_mass=0。

---

## 4）結果（cost×1.5）

過閘 **0／24**。失敗標籤：n_is=24；e_is_nonpos=21；e_oos_nonpos=19；is_ratio=5；oos_keep=2。

| cell | n_is | e_is | e_oos | 代理%/日 | 備註 |
|---|---:|---:|---:|---:|---|
| EURUSD H1 MolClear | 3 | −1.240 | +1.314 | **0.0402** | 正 OOS 近失代理；**e_is＜0**；唔准入 |
| EURUSD H1 MolBoth | 4 | −0.490 | +1.314 | 0.0402 | 同 OOS 代理；e_is＜0；唔准入 |
| XAUUSD H1 MolClear | 5 | +0.063 | +0.954 | 0.0167 | **雙正 e**；n_is＋is_ratio 牆；唔准入 |
| XAUUSD H1 MolBoth | 7 | −0.254 | +0.754 | 0.0221 | 正 OOS；e_is＜0；唔准入 |
| 多數 H4 | 0–2 | ≤0 | ≤0 | — | 月事件＋短窗餓死／極稀 |
| 其餘 H1 | — | 多≤0 | 多≤0 | — | n_is 牆＋e 非正主導 |

距目標：近失代理相對 0.61% ≈**15.2×**；相對 W33 仍 ≈**7.22×**（能力缺口未補）。雙正 e 僅 1 格且樣本牆。`success_claim_3y_100x=false`。

---

## 5）判定

IS-stable **0／24** → **`FAMILY_EXHAUSTED`**。  
唔加格／放寬／改 knobs／重開 SESSION_RANGE／BAR_OHLC／OPENING_GAP／CALENDAR／HCW／session-overlap／event／rollover／asia-london／london-fix／week-open／耗盡系。  
月初流動性近失代理仍遠低目標 → **換下一最短非暫停機制層**。

---

## 6）證據

- Repo：`research/evidence/thick_edge_month_open_liquidity_htf_2026_12_10/`
- 跑日誌：`research/evidence/thick_edge_month_open_liquidity_htf_2026_12_10_run.log`
- 模組：`lib/a6research/month_open_liquidity_htf_{v1,strats_v1}.py`
- Runner：`lib/a6research/scripts/run_month_open_liquidity_htf_v1.py`
- 生成器：`lib/a6research/scripts/_gen_month_open_from_week_open.py`
- 探針：`lib/a6research/scripts/_probe_mol_freq.py`
- 分支：`cursor/month-open-liquidity-htf-715a` @ `C:\workspace\a6cow`
- 全文：`docs/month-open-liquidity-htf-2026-12-10.md`（repo）

---

## 7）下一族

**`quarter-open-liquidity-htf`** — 季初流動性（≠ month-open／week-open／london-fix／asia-london／rollover／event／overlap／SESSION_RANGE／holding-cost-wall／BAR_OHLC／OPENING_GAP／CALENDAR_PAUSE／paused）。ENABLE=false；唔問用戶。

---

## 三句

1. **0／24；`FAMILY_EXHAUSTED`；近失≈0.0402%/日 ≪0.61%。**  
2. **success_claim=false；四→五→六位未達標；雙正 e 僅 1 格（n_is 牆）。**  
3. **下一＝`quarter-open-liquidity-htf`；ENABLE=false。**
