# 百倍所需厚邊搜尋 — cross-vol-shock-htf — 2026-12-10

整理時間：2026-12-10 23:05（香港時間 UTC+8）  
Tracker：**AC-260**（父 **AC-131**）  
誰做：本機工人 `bc-41c14a17-703e-5414-ae08-8b15e8a0f89f` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**日曆暫停**；**session-range 暫停**；**bar-pattern 暫停**；**meanrev-stat 暫停**；**開盤缺口族暫停**；**MP_DAYTYPE_PAUSE**；**BAR_OHLC_GEOM_PAUSE**；**CALENDAR_OPEN_LIQ_PAUSE**；lead-lag／SMT PASS_BELOW／xasset-basis／risk-on-off `FAMILY_EXHAUSTED`／cross-beta `PASS_BELOW`／upstream PASS_BELOW／耗盡族唔重開。  
※ 族名鎖定 **`cross-vol-shock-htf`** — **跨市波動衝擊殘差**：EUR／GBP→US30；XAU／XAG→USTEC；滾動 OLS（無截距）β_v＝Cov(|r_book|,|r_index|)/Var(|r_index|)；ε＝|r_book|−β_v·|r_index|；sε＝sign(r_book)·ε；vol_level＝滾動 Σsε；vol_z＝z(vol_level)；`|vol_z|≥Z_HI=1.50`∧`β_v≥VOL_BETA_MIN=0.15`×CvsMin → 鎖 dir＝sign(vol_z)＋z_ref → **CvsClear＝vol_z 再擴 ≥EXT_Z=0.35**／**CvsFail＝|vol_z|≤Z_FAIL=0.40 崩潰反向**／**CvsBoth**（Clear 優先）；H1 Look=24 Min=2 Fade=6 RT=48 TS=48；H4 Look=12 Min=1 Fade=3 RT=18 TS=18；一日最多一單；**≠ cross-beta 回報殘差（r−β·r）**；**≠ risk-on-off 同時情緒（|idx_z|∧polarity corr）**；**≠ lead-lag 滯後抄回報**；**≠ pair 基差 z（EUR↔GBP／XAU↔XAG）**；**≠ SMT 擺動結構**；**≠ week／month／quarter-open 流動性**；**≠ london-fix／asia-london／rollover／event／overlap／SESSION_RANGE／HCW／BAR_OHLC／OPENING_GAP／CALENDAR_PAUSE／paused**。  
期望≠保證。

能力對齊：四位→五位→六位；24h 專家；$10k→$20–30萬／VPS三年；未過閘唔報已成。

上游：cross-beta-shock 1／24 → `PASS_BELOW_0P61`（≈0.059%/日）→ 本族。

---

## 一句

**族 `cross-vol-shock-htf`（vol-β 閘下已簽波動殘差 z → CvsClear／CvsFail／CvsBoth；EUR／GBP→US30；XAU／XAG→USTEC；H1 Z=1.50 VolBetaMin=0.15 Min=2 Look=24；H4 Min=1 Look=12；≠ cross-beta／risk-on-off／lead-lag／basis-z／SMT／calendar-open-liq／paused；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。主因失敗標籤＝e_is_nonpos=18＋n_is=15＋e_oos_nonpos=14。近失正 OOS 代理≈0.0437%/日（XAUUSD H4 CvsFail；n_is=91；e_is_knife＋is_ratio；唔准入）≪0.61%。結構近閘雙正 e＝XAUUSD H1 CvsFail（n_is=152；只差 oos_keep=0.119；代理≈0.0030%/日；唔准入）／XAUUSD H1 CvsClear（n_is=49；n_is＋oos_keep；代理≈0.0049%/日）／XAUUSD H4 CvsClear（n_is=21；n_is＋is_ratio；代理≈0.0154%/日）。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`cross-corr-break-htf`（跨市相關崩潰殘差；≠ cross-vol／cross-beta／risk-on-off／lead-lag／basis-z／SMT／calendar-open-liq／paused）。**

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
| R13+ | **CALENDAR_OPEN_LIQ_PAUSE**；**BAR_OHLC_GEOM_PAUSE**；**OPENING_GAP_PAUSE**；禁重開 lead-lag／SMT／xasset-basis／risk-on-off／cross-beta／耗盡／PASS_BELOW／HCW／session-overlap／event／rollover／asia-london／london-fix／week／month／quarter-open | **守** |
| 能力 | 四位→五位→六位；24h 專家；$10k→$20–30萬 | **對齊**（0 過閘；唔報達標） |

---

## 1）已耗盡／暫停（本輪唔重開）

上游至 cross-beta 全表維持；**CALENDAR_OPEN_LIQ_PAUSE**／**BAR_OHLC_GEOM_PAUSE**／**SESSION_RANGE_PAUSE**／**OPENING_GAP_PAUSE**／**THICK_EDGE_CALENDAR_PAUSE**／lead-lag／SMT PASS_BELOW／xasset-basis／risk-on-off／cross-beta 維持。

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
| **本輪** `cross-vol-shock-htf` | **0／24 → `FAMILY_EXHAUSTED`** |

---

## 2）機制（跑前鎖）

指數作 **vol-beta 因子**（唔係回報 beta 殘差、唔係同時情緒溫度計、唔係滯後 lead-lag、唔係 FX–FX／金屬–金屬基差 z）：有足夠 β_v ⇒ 絕對波動殘差才有意義；高 |vol_z| ⇒ 簿相對 vol-beta 預期出現異質波動衝擊；Clear／Fail 喺**交易簿**確認波動殘差延續／崩潰。  
結構探針（EURUSD↔US30 H1；非 OOS）：Z_HI=1.50∧VOL_BETA_MIN=0.15∧CvsMin=2 → armed_events≈166／~490 日（一日一單後中低頻）；|z| p50@arm≈1.95；β_v p50@arm≈0.25。

---

## 3）宣告

4 市 × {H1,H4} × {CvsFail,CvsClear,CvsBoth}＝**24**；cost×1.5；oil_mass=0。

---

## 4）結果（cost×1.5）

過閘 **0／24**。失敗標籤：e_is_nonpos=18；n_is=15；e_oos_nonpos=14；is_ratio=8；oos_keep=4；e_is_knife=2。

| cell | n_is | e_is | e_oos | 代理%/日 | 備註 |
|---|---:|---:|---:|---:|---|
| XAUUSD H4 CvsFail | 91 | +0.029 | +0.149 | **0.0437** | 近失代理最高；n_is＋knife＋is_ratio；唔准入 |
| XAUUSD H4 CvsClear | 21 | +0.295 | +0.875 | 0.0154 | 雙正 e；n_is＋is_ratio；唔准入 |
| XAUUSD H1 CvsClear | 49 | +0.106 | +0.042 | 0.0049 | 雙正 e；n_is＋oos_keep；唔准入 |
| XAUUSD H1 CvsFail | 152 | +0.047 | +0.006 | 0.0030 | 雙正 e；只差 oos_keep；唔准入 |
| 其餘多數 | — | ≤0 或稀 | ≤0 | — | e／n_is 牆主導 |

距目標：近失代理相對 0.61% ≈**14.0×**；相對 W33 仍 ≈**7.22×**（能力缺口未補）。`success_claim_3y_100x=false`。

---

## 5）判定

IS-stable **0／24** → **`FAMILY_EXHAUSTED`**。  
唔加格／放寬／改 knobs／重開 cross-beta／lead-lag／SMT／xasset-basis／risk-on-off／CALENDAR_OPEN_LIQ／SESSION_RANGE／BAR_OHLC／OPENING_GAP／CALENDAR／HCW／耗盡系。  
跨市波動衝擊殘差有近失雙正 e 但樣本／衰減牆＋日率代理遠低目標 → **換下一最短非暫停機制層**。

---

## 6）證據

- Repo：`research/evidence/thick_edge_cross_vol_shock_htf_2026_12_10/`
- 跑日誌：`research/evidence/thick_edge_cross_vol_shock_htf_2026_12_10_run.log`
- 模組：`lib/a6research/cross_vol_shock_htf_{v1,strats_v1}.py`
- Runner：`lib/a6research/scripts/run_cross_vol_shock_htf_v1.py`
- 生成器：`lib/a6research/scripts/_gen_cross_vol_from_cross_beta.py`
- 探針：`lib/a6research/scripts/_probe_cvs_freq.py`
- 指數 M5 cache：`research/evidence/wave32_nonoil_2026_12_09/bars/US30_M5_*.npz`、`USTEC_M5_*.npz`
- 分支：`cursor/cross-vol-shock-htf-f89f` @ `C:\workspace\a6cow`
- 全文：`docs/cross-vol-shock-htf-2026-12-10.md`（repo）

---

## 7）下一族

**`cross-corr-break-htf`** — 跨市相關崩潰殘差代理（**非** cross-vol 波動殘差；**非** cross-beta 回報殘差；**非** risk-on-off 同時情緒；**非** lead-lag 滯後抄回報；**非** pair 基差 z；**非** SMT；**非** calendar-open-liq／paused）。ENABLE=false；唔問用戶。

---

## 三句

1. **0／24；`FAMILY_EXHAUSTED`；近失代理≈0.0437%/日 ≪0.61%。**  
2. **success_claim=false；四→五→六位未達標；結構近閘＝XAU H1 CvsFail（oos_keep）／XAU H4 CvsFail（n_is＋knife）。**  
3. **下一＝`cross-corr-break-htf`；ENABLE=false。**
