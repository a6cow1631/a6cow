# 百倍所需厚邊搜尋 — cross-dispersion-htf — 2026-12-10

整理時間：2026-12-10 23:20（香港時間 UTC+8）  
Tracker：**AC-262**（父 **AC-131**）  
誰做：本機工人 `bc-4c947618-e801-5fc9-9046-a65c0a8058b0` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**日曆暫停**；**session-range 暫停**；**bar-pattern 暫停**；**meanrev-stat 暫停**；**開盤缺口族暫停**；**MP_DAYTYPE_PAUSE**；**BAR_OHLC_GEOM_PAUSE**；**CALENDAR_OPEN_LIQ_PAUSE**；lead-lag／SMT PASS_BELOW／xasset-basis／risk-on-off／cross-vol／cross-corr `FAMILY_EXHAUSTED`／cross-beta `PASS_BELOW`／upstream PASS_BELOW／耗盡族唔重開。  
※ 族名鎖定 **`cross-dispersion-htf`** — **跨市離散衝擊殘差**：EUR／GBP→US30；XAU／XAG→USTEC；disp＝mean(|r_book−r_index|)；disp_z＝z(disp)；rel_z＝z(Σ(r_book−r_index))；`disp_z≥Z_HI=1.50`∧`disp≥DISP_FLOOR=0.00015`×CdspMin → 鎖 dir＝sign(rel_z)＋z_ref＝disp_z → **CdspClear＝disp_z 再擴 ≥EXT_Z=0.35**／**CdspFail＝disp_z≤Z_FAIL=0.40 離散消退反向**／**CdspBoth**（Clear 優先）；H1 Look=24 Min=2 Fade=6 RT=48 TS=48；H4 Look=12 Min=1 Fade=3 RT=18 TS=18；一日最多一單；**≠ cross-corr Pearson 崩潰**；**≠ cross-vol 已簽波動殘差（|r|−β_v·|r|）**；**≠ cross-beta 回報殘差（r−β·r）**；**≠ risk-on-off 同時情緒（|idx_z|∧高 corr）**；**≠ lead-lag 滯後抄回報**；**≠ pair 基差 z（EUR↔GBP／XAU↔XAG）**；**≠ SMT 擺動結構**；**≠ week／month／quarter-open 流動性**；**≠ london-fix／asia-london／rollover／event／overlap／SESSION_RANGE／HCW／BAR_OHLC／OPENING_GAP／CALENDAR_PAUSE／paused**。  
期望≠保證。

能力對齊：四位→五位→六位；24h 專家；$10k→$20–30萬／VPS三年；未過閘唔報已成。

上游：cross-corr-break 0／24 → `FAMILY_EXHAUSTED`（近失≈0.018%/日）→ 本族。

---

## 一句

**族 `cross-dispersion-htf`（disp≥0.00015 離散閘下 disp_z → CdspClear／CdspFail／CdspBoth；EUR／GBP→US30；XAU／XAG→USTEC；H1 Z=1.50 DispFloor=0.00015 Min=2 Look=24；H4 Min=1 Look=12；≠ cross-corr／cross-vol／cross-beta／risk-on-off／lead-lag／basis-z／SMT／calendar-open-liq／paused；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。主因失敗標籤＝n_is=20＋e_is_nonpos=19＋e_oos_nonpos=16。近失正 OOS 代理≈0.0702%/日（XAUUSD H1 CdspClear；n_is=39；is_ratio；唔准入）≪0.61%。結構近閘雙正 e＝XAUUSD H1 CdspClear（n_is=39；n_is＋is_ratio；代理≈0.0702%/日）／GBPUSD H4 CdspFail（n_is=56；n_is＋is_ratio；代理≈0.0624%/日）／GBPUSD H4 CdspBoth（n_is=65；只差 n_is；代理≈0.0289%/日）。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`cross-idio-htf`（跨市特異殘差；≠ cross-dispersion／cross-corr／cross-vol／cross-beta／risk-on-off／lead-lag／basis-z／SMT／calendar-open-liq／paused）。**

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
| R13+ | **CALENDAR_OPEN_LIQ_PAUSE**；**BAR_OHLC_GEOM_PAUSE**；**OPENING_GAP_PAUSE**；禁重開 lead-lag／SMT／xasset-basis／risk-on-off／cross-vol／cross-corr／cross-beta／耗盡／PASS_BELOW／HCW／session-overlap／event／rollover／asia-london／london-fix／week／month／quarter-open | **守** |
| 能力 | 四位→五位→六位；24h 專家；$10k→$20–30萬 | **對齊**（0 過閘；唔報達標） |

---

## 1）已耗盡／暫停（本輪唔重開）

上游至 cross-corr 全表維持；**CALENDAR_OPEN_LIQ_PAUSE**／**BAR_OHLC_GEOM_PAUSE**／**SESSION_RANGE_PAUSE**／**OPENING_GAP_PAUSE**／**THICK_EDGE_CALENDAR_PAUSE**；lead-lag／SMT PASS_BELOW／xasset-basis／risk-on-off／cross-beta／cross-vol／cross-corr 維持。

| 族／實驗 | 狀態 |
|---|---|
| 上游至 path／CLV／BD／WA／OL／SB／RR | **BAR_OHLC_GEOM_PAUSE**／各 `FAMILY_EXHAUSTED` |
| holding-cost-wall | **1／24 → `PASS_BELOW_0P61`**（唔重開） |
| session-overlap／event／rollover／asia-london／london-fix／week／month／quarter-open | **各 0／24 → `FAMILY_EXHAUSTED`**（唔重開） |
| 開盤缺口族／session-range／bar／meanrev／MP 日型／日曆季節 | **各暫停維持** |
| xasset-leadlag | **EDGE_LIFT 暫停**（唔重開假變體） |
| smt-divergence | **PASS_BELOW_0P61**（唔重開） |
| xasset-basis-proxy | **0／24 → `FAMILY_EXHAUSTED`**（唔重開） |
| risk-on-off-proxy | **0／24 → `FAMILY_EXHAUSTED`**（唔重開） |
| cross-beta-shock | **1／24 → `PASS_BELOW_0P61`**（唔重開） |
| cross-vol-shock | **0／24 → `FAMILY_EXHAUSTED`**（唔重開） |
| cross-corr-break | **0／24 → `FAMILY_EXHAUSTED`**（唔重開） |
| **本輪** `cross-dispersion-htf` | **0／24 → `FAMILY_EXHAUSTED`** |

---

## 2）機制（跑前鎖）

指數作 **離散衝擊閘**（唔係相關崩潰、唔係波動殘差、唔係回報 beta 殘差、唔係高相關同時情緒、唔係滯後 lead-lag、唔係 FX–FX／金屬–金屬基差 z）：disp＝mean(|r_book−r_index|) 必須高（≥DISP_FLOOR）且 disp_z 高 ⇒ 跨市回報離散相對歷史衝擊；rel_z＝z(Σ(r_book−r_index)) 鎖簿相對殘差方向（**非** β 調整）；Clear／Fail 喺**交易簿**確認離散延續／消退。  
結構探針（EURUSD↔US30 H1；非 OOS）：Z_HI=1.50∧DISP_FLOOR=0.00015∧CdspMin=2 → armed_events≈225／~490 日（一日一單後中低頻）；disp_z p50@arm≈1.94；disp p50@arm≈0.00117。

---

## 3）宣告

4 市 × {H1,H4} × {CdspFail,CdspClear,CdspBoth}＝**24**；cost×1.5；oil_mass=0。

---

## 4）結果（cost×1.5）

過閘 **0／24**。失敗標籤：n_is=20；e_is_nonpos=19；e_oos_nonpos=16；is_ratio=7；oos_keep=2。

| cell | n_is | e_is | e_oos | 代理%/日 | 備註 |
|---|---:|---:|---:|---:|---|
| XAUUSD H1 CdspClear | 39 | +0.154 | +0.600 | **0.0702** | 近失代理最高；雙正 e；n_is＋is_ratio；唔准入 |
| GBPUSD H4 CdspFail | 56 | +0.181 | +0.364 | 0.0624 | 雙正 e；n_is＋is_ratio；唔准入 |
| GBPUSD H4 CdspBoth | 65 | +0.107 | +0.131 | 0.0289 | 雙正 e；只差 n_is；唔准入 |
| 其餘多數 | — | ≤0 或稀 | ≤0 | — | n_is＋e 牆主導 |

距目標：近失代理相對 0.61% ≈**8.70×**；相對 W33 仍 ≈**7.22×**（能力缺口未補）。`success_claim_3y_100x=false`。

---

## 5）判定

IS-stable **0／24** → **`FAMILY_EXHAUSTED`**。  
唔加格／放寬／改 knobs／重開 cross-corr／cross-vol／cross-beta／lead-lag／SMT／xasset-basis／risk-on-off／CALENDAR_OPEN_LIQ／SESSION_RANGE／BAR_OHLC／OPENING_GAP／CALENDAR／HCW／耗盡系。  
跨市離散衝擊殘差有近失雙正 e 但樣本牆＋日率代理遠低目標 → **換下一最短非暫停機制層**。

---

## 6）證據

- Repo：`research/evidence/thick_edge_cross_dispersion_htf_2026_12_10/`
- 跑日誌：`research/evidence/thick_edge_cross_dispersion_htf_2026_12_10_run.log`
- 模組：`lib/a6research/cross_dispersion_htf_{v1,strats_v1}.py`
- Runner：`lib/a6research/scripts/run_cross_dispersion_htf_v1.py`
- 生成器：`lib/a6research/scripts/_gen_cross_dispersion_from_cross_corr.py`
- 探針：`lib/a6research/scripts/_probe_cdsp_freq.py`
- 指數 M5 cache：`research/evidence/wave32_nonoil_2026_12_09/bars/US30_M5_*.npz`、`USTEC_M5_*.npz`
- 分支：`cursor/cross-dispersion-htf-58b0` @ `C:\workspace\a6cow`
- 全文：`docs/cross-dispersion-htf-2026-12-10.md`（repo）

---

## 7）下一族

**`cross-idio-htf`** — 跨市特異殘差代理（**非** cross-dispersion 離散 |gap|；**非** cross-corr 相關崩潰；**非** cross-vol 波動殘差；**非** cross-beta 回報殘差；**非** risk-on-off 同時情緒；**非** lead-lag 滯後抄回報；**非** pair 基差 z；**非** SMT；**非** calendar-open-liq／paused）。ENABLE=false；唔問用戶。

---

## 三句

1. **0／24；`FAMILY_EXHAUSTED`；近失代理≈0.0702%/日 ≪0.61%。**  
2. **success_claim=false；四→五→六位未達標；結構近閘＝XAU H1 CdspClear（n_is＋is_ratio）／GBP H4 CdspFail（n_is＋is_ratio）／GBP H4 CdspBoth（n_is）。**  
3. **下一＝`cross-idio-htf`；ENABLE=false。**
