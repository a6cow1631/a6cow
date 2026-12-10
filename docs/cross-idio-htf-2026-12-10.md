# 百倍所需厚邊搜尋 — cross-idio-htf — 2026-12-10

整理時間：2026-12-10 23:30（香港時間 UTC+8）  
Tracker：**AC-263**（父 **AC-131**）  
誰做：本機工人 `bc-93f48458-c952-5853-9859-1526f84ab0df` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**日曆暫停**；**session-range 暫停**；**bar-pattern 暫停**；**meanrev-stat 暫停**；**開盤缺口族暫停**；**MP_DAYTYPE_PAUSE**；**BAR_OHLC_GEOM_PAUSE**；**CALENDAR_OPEN_LIQ_PAUSE**；lead-lag／SMT PASS_BELOW／xasset-basis／risk-on-off／cross-vol／cross-corr／cross-dispersion `FAMILY_EXHAUSTED`／cross-beta `PASS_BELOW`／upstream PASS_BELOW／耗盡族唔重開。  
※ 族名鎖定 **`cross-idio-htf`** — **跨市特異殘差**：EUR↔GBP／XAU↔XAG sleeve EW；idio＝r_book−0.5·(r_book+r_peer)；idio_z＝z(Σidio)；abs＝mean(|idio|)；`|idio_z|≥Z_HI=1.50`∧`abs≥IDIO_FLOOR=0.00015`×CidioMin → 鎖 dir＝sign(idio_z)＋z_ref＝idio_z → **CidioClear＝|idio_z| 再擴 ≥EXT_Z=0.35**／**CidioFail＝|idio_z|≤Z_FAIL=0.40 特異消退反向**／**CidioBoth**（Clear 優先）；H1 Look=24 Min=2 Fade=6 RT=48 TS=48；H4 Look=12 Min=1 Fade=3 RT=18 TS=18；一日最多一單；**≠ cross-dispersion 離散 |gap|（vs 指數）**；**≠ cross-corr Pearson 崩潰**；**≠ cross-vol 已簽波動殘差（|r|−β_v·|r|）**；**≠ cross-beta 回報殘差（r−β·r vs 指數）**；**≠ risk-on-off 同時情緒（|idx_z|∧高 corr）**；**≠ lead-lag 滯後抄回報**；**≠ pair 基差 z（log 價差∧corr）**；**≠ SMT 擺動結構**；**≠ week／month／quarter-open 流動性**；**≠ london-fix／asia-london／rollover／event／overlap／SESSION_RANGE／HCW／BAR_OHLC／OPENING_GAP／CALENDAR_PAUSE／paused**。  
期望≠保證。

能力對齊：四位→五位→六位；24h 專家；$10k→$20–30萬／VPS三年；未過閘唔報已成。

上游：cross-dispersion 0／24 → `FAMILY_EXHAUSTED`（近失≈0.070%/日）→ 本族。

---

## 一句

**族 `cross-idio-htf`（abs≥0.00015 特異閘下 |idio_z| → CidioClear／CidioFail／CidioBoth；EUR↔GBP；XAU↔XAG；H1 Z=1.50 IdioFloor=0.00015 Min=2 Look=24；H4 Min=1 Look=12；≠ cross-dispersion／cross-corr／cross-vol／cross-beta／risk-on-off／lead-lag／basis-z／SMT／calendar-open-liq／paused；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。主因失敗標籤＝e_oos_nonpos=21＋e_is_nonpos=18＋n_is=8。近失正 OOS 代理≈0.0309%/日（GBPUSD H1 CidioFail；n_is=153；e_is＜0；唔准入）≪0.61%。零雙正 e 格。結構最近閘＝XAUUSD H1 CidioFail（n_is=204；e_is＋／e_oos−；oos_keep；唔准入）。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`cross-rank-htf`（跨市截面排名衝擊；≠ cross-idio／cross-dispersion／cross-corr／cross-vol／cross-beta／risk-on-off／lead-lag／basis-z／SMT／calendar-open-liq／paused）。**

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
| R13+ | **CALENDAR_OPEN_LIQ_PAUSE**；**BAR_OHLC_GEOM_PAUSE**；**OPENING_GAP_PAUSE**；禁重開 lead-lag／SMT／xasset-basis／risk-on-off／cross-vol／cross-corr／cross-beta／cross-dispersion／耗盡／PASS_BELOW／HCW／session-overlap／event／rollover／asia-london／london-fix／week／month／quarter-open | **守** |
| 能力 | 四位→五位→六位；24h 專家；$10k→$20–30萬 | **對齊**（0 過閘；唔報達標） |

---

## 1）已耗盡／暫停（本輪唔重開）

上游至 cross-dispersion 全表維持；**CALENDAR_OPEN_LIQ_PAUSE**／**BAR_OHLC_GEOM_PAUSE**／**SESSION_RANGE_PAUSE**／**OPENING_GAP_PAUSE**／**THICK_EDGE_CALENDAR_PAUSE**；lead-lag／SMT PASS_BELOW／xasset-basis／risk-on-off／cross-beta／cross-vol／cross-corr／cross-dispersion 維持。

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
| cross-dispersion-htf | **0／24 → `FAMILY_EXHAUSTED`**（唔重開） |
| **本輪** `cross-idio-htf` | **0／24 → `FAMILY_EXHAUSTED`** |

---

## 2）機制（跑前鎖）

同 sleeve 同伴作 **EW 截面特異殘差閘**（唔係指數離散、唔係相關崩潰、唔係波動／beta 殘差、唔係高相關同時情緒、唔係滯後 lead-lag、唔係 log 價差基差 z）：r_ew＝0.5·(r_book+r_peer)；idio＝r_book−r_ew；|idio_z| 必須高且 abs＝mean(|idio|)≥IDIO_FLOOR ⇒ 特異殘差相對歷史衝擊；dir＝sign(idio_z)；Clear／Fail 喺**交易簿**確認特異延續／消退。  
結構探針（EURUSD↔GBPUSD H1；非 OOS）：Z_HI=1.50∧IDIO_FLOOR=0.00015∧CidioMin=2 → armed_events≈266／~490 日（一日一單後中低頻）；|idio_z| p50@arm≈1.98；abs p50@arm≈0.00019。

---

## 3）宣告

4 市 × {H1,H4} × {CidioFail,CidioClear,CidioBoth}＝**24**；cost×1.5；oil_mass=0。

---

## 4）結果（cost×1.5）

過閘 **0／24**。失敗標籤：e_oos_nonpos=21；e_is_nonpos=18；n_is=8；oos_keep=6；is_ratio=3；e_is_knife=1。

| cell | n_is | e_is | e_oos | 代理%/日 | 備註 |
|---|---:|---:|---:|---:|---|
| GBPUSD H1 CidioFail | 153 | −0.124 | +0.115 | **0.0309** | 近失正 OOS 代理最高；e_is＜0；唔准入 |
| XAUUSD H4 CidioClear | 24 | −0.438 | +0.134 | 0.0086 | e_is＜0；n_is；唔准入 |
| XAGUSD H4 CidioClear | 27 | −0.045 | +0.126 | 0.0081 | e_is＜0；n_is；唔准入 |
| XAUUSD H1 CidioFail | 204 | +0.065 | −0.130 | — | 結構最近閘；e_oos−＋oos_keep；唔准入 |
| 其餘多數 | — | ≤0 或稀 | ≤0 | — | e 牆主導；**零雙正 e** |

距目標：近失代理相對 0.61% ≈**19.78×**；相對 W33 仍 ≈**7.22×**（能力缺口未補）。`success_claim_3y_100x=false`。

---

## 5）判定

IS-stable **0／24** → **`FAMILY_EXHAUSTED`**。  
唔加格／放寬／改 knobs／重開 cross-dispersion／cross-corr／cross-vol／cross-beta／lead-lag／SMT／xasset-basis／risk-on-off／CALENDAR_OPEN_LIQ／SESSION_RANGE／BAR_OHLC／OPENING_GAP／CALENDAR／HCW／耗盡系。  
跨市特異殘差無雙正 e；樣本／衰減牆＋日率代理遠低目標 → **換下一最短非暫停機制層**。

---

## 6）證據

- Repo：`research/evidence/thick_edge_cross_idio_htf_2026_12_10/`
- 跑日誌：`research/evidence/thick_edge_cross_idio_htf_2026_12_10_run.log`
- 模組：`lib/a6research/cross_idio_htf_{v1,strats_v1}.py`
- Runner：`lib/a6research/scripts/run_cross_idio_htf_v1.py`
- 生成器：`lib/a6research/scripts/_gen_cross_idio_from_cross_dispersion.py`
- 探針：`lib/a6research/scripts/_probe_cidio_freq.py`
- 分支：`cursor/cross-idio-htf-b0df` @ `C:\workspace\a6cow`
- 全文：`docs/cross-idio-htf-2026-12-10.md`（repo）

---

## 7）下一族

**`cross-rank-htf`** — 跨市截面排名衝擊代理（**非** cross-idio EW 特異殘差；**非** cross-dispersion 離散 |gap|；**非** cross-corr 相關崩潰；**非** cross-vol 波動殘差；**非** cross-beta 回報殘差；**非** risk-on-off 同時情緒；**非** lead-lag 滯後抄回報；**非** pair 基差 z；**非** SMT；**非** calendar-open-liq／paused）。ENABLE=false；唔問用戶。

---

## 三句

1. **0／24；`FAMILY_EXHAUSTED`；近失代理≈0.0309%/日 ≪0.61%。**  
2. **success_claim=false；四→五→六位未達標；零雙正 e；結構最近閘＝XAU H1 CidioFail（e_oos−）。**  
3. **下一＝`cross-rank-htf`；ENABLE=false。**
