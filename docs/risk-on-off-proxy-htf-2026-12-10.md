# 百倍所需厚邊搜尋 — risk-on-off-proxy-htf — 2026-12-10

整理時間：2026-12-10 22:53（香港時間 UTC+8）  
Tracker：**AC-258**（父 **AC-131**）  
誰做：本機工人 `bc-d2fdd5e9-1099-5ad0-b2e9-dd4cbe71b5cb` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**日曆暫停**；**session-range 暫停**；**bar-pattern 暫停**；**meanrev-stat 暫停**；**開盤缺口族暫停**；**MP_DAYTYPE_PAUSE**；**BAR_OHLC_GEOM_PAUSE**；**CALENDAR_OPEN_LIQ_PAUSE**；lead-lag／SMT PASS_BELOW／xasset-basis `FAMILY_EXHAUSTED`／upstream PASS_BELOW／耗盡族唔重開。  
※ 族名鎖定 **`risk-on-off-proxy-htf`** — **指數 vs FX／金屬同時風險情緒代理**：EUR／GBP→US30（pol=+1 風險貨幣）；XAU／XAG→USTEC（pol=−1 避險）；`idx_z=rolling zscore(log C_index,LOOK)`；`corr=rolling Pearson(Δlog_book, polarity·Δlog_index, LOOK)`；`|idx_z|≥Z_HI=1.50`∧`corr≥CORR_HI=0.25`×RooMin → 鎖 dir＝polarity·sign(idx_z)＋z_ref → **RooClear＝idx_z 再擴 ≥EXT_Z=0.35**／**RooFail＝|idx_z|≤Z_FAIL=0.40 崩潰反向**／**RooBoth**（Clear 優先）；H1 Look=24 Min=2 Fade=6 RT=48 TS=48；H4 Look=12 Min=1 Fade=3 RT=18 TS=18；一日最多一單；**≠ lead-lag 滯後抄回報**；**≠ pair 基差 z（EUR↔GBP／XAU↔XAG）**；**≠ SMT 擺動結構**；**≠ week／month／quarter-open 流動性**；**≠ london-fix／asia-london／rollover／event／overlap／SESSION_RANGE／HCW／BAR_OHLC／OPENING_GAP／CALENDAR_PAUSE／paused**。  
期望≠保證。

能力對齊：四位→五位→六位；24h 專家；$10k→$20–30萬／VPS三年；未過閘唔報已成。

上游：xasset-basis-proxy 0／24 → `FAMILY_EXHAUSTED`（近失≈0.061%/日）→ 本族。

---

## 一句

**族 `risk-on-off-proxy-htf`（指數風險 z∧polarity corr 閘 → RooClear／RooFail／RooBoth；EUR／GBP→US30 pol=+1；XAU／XAG→USTEC pol=−1；H1 Z=1.50 Corr=0.25 Min=2 Look=24；H4 Min=1 Look=12；≠ lead-lag／basis-z／SMT／calendar-open-liq／paused；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。主因失敗標籤＝n_is=20＋e_oos_nonpos=18＋e_is_nonpos=16。近失正 OOS 代理≈0.0192%/日（GBPUSD H4 RooClear；n_is=15；e_is＜0；唔准入）≪0.61%。結構最近閘＝EURUSD H1 RooFail（n_is=110；雙正 e；只差 oos_keep=0.233；代理≈0.0123%/日；唔准入）。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`cross-beta-shock-htf`（跨市 beta 衝擊殘差代理；≠ risk-on-off／lead-lag／pair 基差 z／SMT／calendar-open-liq／paused）。**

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
| R13+ | **CALENDAR_OPEN_LIQ_PAUSE**；**BAR_OHLC_GEOM_PAUSE**；**OPENING_GAP_PAUSE**；禁重開 lead-lag／SMT／xasset-basis／耗盡／PASS_BELOW／HCW／session-overlap／event／rollover／asia-london／london-fix／week／month／quarter-open | **守** |
| 能力 | 四位→五位→六位；24h 專家；$10k→$20–30萬 | **對齊**（0 過閘；唔報達標） |

---

## 1）已耗盡／暫停（本輪唔重開）

上游至 xasset-basis 全表維持；**CALENDAR_OPEN_LIQ_PAUSE**／**BAR_OHLC_GEOM_PAUSE**／**SESSION_RANGE_PAUSE**／**OPENING_GAP_PAUSE**／**THICK_EDGE_CALENDAR_PAUSE**／lead-lag／SMT PASS_BELOW／xasset-basis 維持。

| 族／實驗 | 狀態 |
|---|---|
| 上游至 path／CLV／BD／WA／OL／SB／RR | **BAR_OHLC_GEOM_PAUSE**／各 `FAMILY_EXHAUSTED` |
| holding-cost-wall | **1／24 → `PASS_BELOW_0P61`**（唔重開） |
| session-overlap／event／rollover／asia-london／london-fix／week／month／quarter-open | **各 0／24 → `FAMILY_EXHAUSTED`**（唔重開） |
| 開盤缺口族／session-range／bar／meanrev／MP 日型／日曆季節 | **各暫停維持** |
| xasset-leadlag | **EDGE_LIFT 暫停**（唔重開假變體） |
| smt-divergence | **PASS_BELOW_0P61**（唔重開） |
| xasset-basis-proxy | **0／24 → `FAMILY_EXHAUSTED`**（唔重開） |
| **本輪** `risk-on-off-proxy-htf` | **0／24 → `FAMILY_EXHAUSTED`** |

---

## 2）機制（跑前鎖）

指數（US30／USTEC）作**同時風險情緒溫度計**（唔係滯後 lead-lag、唔係 FX–FX／金屬–金屬基差 z、唔係 SMT 擺動）：高 |idx_z| ⇒ 風險狀態極端；polarity corr 閘 ⇒ 簿同指數共動方向符合風險／避險定義；Clear／Fail 喺**交易簿**確認。  
結構探針（EURUSD↔US30 H1；非 OOS）：Z_HI=1.50∧CORR_HI=0.25∧RooMin=2 → armed_events≈230／~490 日（一日一單後中低頻）；|z| p50@arm≈1.98；corr p50@arm≈0.45。XAU↔USTEC haven 較稀（events≈27）。

---

## 3）宣告

4 市 × {H1,H4} × {RooFail,RooClear,RooBoth}＝**24**；cost×1.5；oil_mass=0。

---

## 4）結果（cost×1.5）

過閘 **0／24**。失敗標籤：n_is=20；e_oos_nonpos=18；e_is_nonpos=16；oos_keep=6；is_ratio=3；e_is_knife=1。

| cell | n_is | e_is | e_oos | 代理%/日 | 備註 |
|---|---:|---:|---:|---:|---|
| GBPUSD H4 RooClear | 15 | −0.272 | +0.523 | **0.0192** | 近失正 OOS 代理；e_is＜0；唔准入 |
| EURUSD H1 RooFail | 110 | +0.141 | +0.033 | 0.0123 | 雙正 e；只差 oos_keep；唔准入 |
| XAUUSD H4 RooClear | 5 | +0.149 | +1.949 | 0.0114 | n_is＋is_ratio 牆 |
| XAGUSD H1 RooBoth | 12 | +0.435 | +0.355 | 0.0041 | 雙正 e；只差 n_is；唔准入 |
| 其餘多數 | — | ≤0 或稀 | ≤0 | — | e／n_is 牆主導 |

距目標：近失代理相對 0.61% ≈**31.8×**；相對 W33 仍 ≈**7.22×**（能力缺口未補）。`success_claim_3y_100x=false`。

---

## 5）判定

IS-stable **0／24** → **`FAMILY_EXHAUSTED`**。  
唔加格／放寬／改 knobs／重開 lead-lag／SMT／xasset-basis／CALENDAR_OPEN_LIQ／SESSION_RANGE／BAR_OHLC／OPENING_GAP／CALENDAR／HCW／耗盡系。  
指數同時風險情緒代理未抬邊至 0.61%/日 → **換下一最短非暫停機制層**。

---

## 6）證據

- Repo：`research/evidence/thick_edge_risk_on_off_proxy_htf_2026_12_10/`
- 跑日誌：`research/evidence/thick_edge_risk_on_off_proxy_htf_2026_12_10_run.log`
- 模組：`lib/a6research/risk_on_off_proxy_htf_{v1,strats_v1}.py`
- Runner：`lib/a6research/scripts/run_risk_on_off_proxy_htf_v1.py`
- 生成器：`lib/a6research/scripts/_gen_risk_on_off_from_basis.py`
- 探針：`lib/a6research/scripts/_probe_roo_freq.py`
- 指數 M5 cache：`research/evidence/wave32_nonoil_2026_12_09/bars/US30_M5_*.npz`、`USTEC_M5_*.npz`
- 分支：`cursor/risk-on-off-proxy-htf-b5cb` @ `C:\workspace\a6cow`
- 全文：`docs/risk-on-off-proxy-htf-2026-12-10.md`（repo）

---

## 7）下一族

**`cross-beta-shock-htf`** — 跨市 beta 衝擊殘差代理（**非** risk-on-off 同時情緒；**非** lead-lag 滯後抄回報；**非** pair 基差 z；**非** SMT；**非** calendar-open-liq／paused）。ENABLE=false；唔問用戶。

---

## 三句

1. **0／24；`FAMILY_EXHAUSTED`；近失≈0.0192%/日 ≪0.61%。**  
2. **success_claim=false；四→五→六位未達標；結構近閘＝EUR H1 RooFail（oos_keep 牆）。**  
3. **下一＝`cross-beta-shock-htf`；ENABLE=false。**
