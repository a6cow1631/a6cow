# 百倍所需厚邊搜尋 — xasset-basis-proxy-htf — 2026-12-10

整理時間：2026-12-10 23:05（香港時間 UTC+8）  
Tracker：**AC-257**（父 **AC-131**）  
誰做：本機工人 `bc-c26875bd-360e-5d4d-aff0-e04f388a7f32` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**日曆暫停**；**session-range 暫停**；**bar-pattern 暫停**；**meanrev-stat 暫停**；**開盤缺口族暫停**；**MP_DAYTYPE_PAUSE**；**BAR_OHLC_GEOM_PAUSE**；**CALENDAR_OPEN_LIQ_PAUSE**；lead-lag／SMT PASS_BELOW／upstream PASS_BELOW／耗盡族唔重開。  
※ 族名鎖定 **`xasset-basis-proxy-htf`** — **跨市基差／相關代理**：EUR↔GBP／XAU↔XAG；`basis=log(C_t)−log(C_r)`；`z=rolling zscore(basis,LOOK)`；`corr=rolling Pearson(Δlog_t,Δlog_r,LOOK)`；`|z|≥Z_HI=1.50`∧`corr≥CORR_HI=0.55`×BpxMin → 鎖 dir＝sign(z)＋z_ref → **BpxClear＝z 再擴 ≥EXT_Z=0.35**／**BpxFail＝|z|≤Z_FAIL=0.40 崩潰反向**／**BpxBoth**（Clear 優先）；H1 Look=24 Min=2 Fade=6 RT=48 TS=48；H4 Look=12 Min=1 Fade=3 RT=18 TS=18；一日最多一單；**≠ lead-lag 滯後抄回報**；**≠ SMT 擺動結構**；**≠ 無 corr 閘 pair-z 均值回歸**；**≠ week／month／quarter-open 流動性**；**≠ london-fix／asia-london／rollover／event／overlap／SESSION_RANGE／HCW／BAR_OHLC／OPENING_GAP／CALENDAR_PAUSE／paused**。  
期望≠保證。

能力對齊：四位→五位→六位；24h 專家；$10k→$20–30萬／VPS三年；未過閘唔報已成。

上游：quarter-open-liquidity 0／24 → `FAMILY_EXHAUSTED`（近失≈0.022%/日）＋ **CALENDAR_OPEN_LIQ_PAUSE** → 本族。

---

## 一句

**族 `xasset-basis-proxy-htf`（跨市 log-basis z∧corr 閘 → BpxClear／BpxFail／BpxBoth；EUR↔GBP／XAU↔XAG；H1 Z=1.50 Corr=0.55 Min=2 Look=24；H4 Min=1 Look=12；≠ lead-lag／SMT／bare pair-z／calendar-open-liq／paused；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。主因失敗標籤＝e_oos_nonpos=19＋e_is_nonpos=18＋n_is=10。近失正 OOS 代理≈0.0613%/日（XAUUSD H1 BpxClear；n_is=55；雙正 e；is_ratio=0.212；唔准入）≪0.61%。零過閘格。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`risk-on-off-proxy-htf`（指數 vs FX／金屬同時風險情緒代理；≠ lead-lag／pair 基差 z／SMT／calendar-open-liq／paused）。**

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
| R13+ | **CALENDAR_OPEN_LIQ_PAUSE**；**BAR_OHLC_GEOM_PAUSE**；**OPENING_GAP_PAUSE**；禁重開 lead-lag／SMT／耗盡／PASS_BELOW／HCW／session-overlap／event／rollover／asia-london／london-fix／week／month／quarter-open | **守** |
| 能力 | 四位→五位→六位；24h 專家；$10k→$20–30萬 | **對齊**（0 過閘；唔報達標） |

---

## 1）已耗盡／暫停（本輪唔重開）

上游至 quarter-open 全表維持；**CALENDAR_OPEN_LIQ_PAUSE**／**BAR_OHLC_GEOM_PAUSE**／**SESSION_RANGE_PAUSE**／**OPENING_GAP_PAUSE**／**THICK_EDGE_CALENDAR_PAUSE**／lead-lag／SMT PASS_BELOW 維持。

| 族／實驗 | 狀態 |
|---|---|
| 上游至 path／CLV／BD／WA／OL／SB／RR | **BAR_OHLC_GEOM_PAUSE**／各 `FAMILY_EXHAUSTED` |
| holding-cost-wall | **1／24 → `PASS_BELOW_0P61`**（唔重開） |
| session-overlap／event／rollover／asia-london／london-fix／week／month／quarter-open | **各 0／24 → `FAMILY_EXHAUSTED`**（唔重開） |
| 開盤缺口族／session-range／bar／meanrev／MP 日型／日曆季節 | **各暫停維持** |
| xasset-leadlag | **EDGE_LIFT 暫停**（唔重開假變體） |
| smt-divergence | **PASS_BELOW_0P61**（唔重開） |
| **本輪** `xasset-basis-proxy-htf` | **0／24 → `FAMILY_EXHAUSTED`** |

---

## 2）機制（跑前鎖）

跨市基差作**相關代理**（唔係滯後 lead-lag、唔係 SMT 擺動、唔係無 corr 閘嘅 pair-z 均值回歸）：高 corr ⇒ 對偶市當共享風險籃；極端 |z| ⇒ 相對基差錯位壓力；Clear／Fail 喺**交易簿**確認。  
結構探針（EURUSD↔GBPUSD H1；非 OOS）：Z_HI=1.50∧CORR_HI=0.55∧BpxMin=2 → armed_events≈401／~490 日（一日一單後中低頻）；|z| p50@arm≈1.96；corr p50@arm≈0.83。

---

## 3）宣告

4 市 × {H1,H4} × {BpxFail,BpxClear,BpxBoth}＝**24**；cost×1.5；oil_mass=0。

---

## 4）結果（cost×1.5）

過閘 **0／24**。失敗標籤：e_oos_nonpos=19；e_is_nonpos=18；n_is=10；is_ratio=5；oos_keep=5；e_is_knife=1。

| cell | n_is | e_is | e_oos | 代理%/日 | 備註 |
|---|---:|---:|---:|---:|---|
| XAUUSD H1 BpxClear | 55 | +0.106 | +0.499 | **0.0613** | 雙正 e 近失代理；n_is＋is_ratio 牆；唔准入 |
| XAGUSD H1 BpxFail | 171 | −0.101 | +0.054 | 0.0333 | e_is＜0；唔准入 |
| XAGUSD H1 BpxBoth | 210 | −0.015 | +0.046 | 0.0320 | e_is＜0；唔准入 |
| GBPUSD H4 BpxClear | 26 | −0.293 | +0.045 | 0.0036 | n_is＋e_is 牆 |
| 其餘多數 | — | ≤0 | ≤0 | — | e 非正主導 |

距目標：近失代理相對 0.61% ≈**10.0×**；相對 W33 仍 ≈**7.22×**（能力缺口未補）。`success_claim_3y_100x=false`。

---

## 5）判定

IS-stable **0／24** → **`FAMILY_EXHAUSTED`**。  
唔加格／放寬／改 knobs／重開 lead-lag／SMT／CALENDAR_OPEN_LIQ／SESSION_RANGE／BAR_OHLC／OPENING_GAP／CALENDAR／HCW／耗盡系。  
跨市基差／相關代理未抬邊至 0.61%/日 → **換下一最短非暫停機制層**。

---

## 6）證據

- Repo：`research/evidence/thick_edge_xasset_basis_proxy_htf_2026_12_10/`
- 跑日誌：`research/evidence/thick_edge_xasset_basis_proxy_htf_2026_12_10_run.log`
- 模組：`lib/a6research/xasset_basis_proxy_htf_{v1,strats_v1}.py`
- Runner：`lib/a6research/scripts/run_xasset_basis_proxy_htf_v1.py`
- 生成器：`lib/a6research/scripts/_gen_xasset_basis_from_smt.py`
- 探針：`lib/a6research/scripts/_probe_bpx_freq.py`
- 分支：`cursor/xasset-basis-proxy-htf-7f32` @ `C:\workspace\a6cow`
- 全文：`docs/xasset-basis-proxy-htf-2026-12-10.md`（repo）

---

## 7）下一族

**`risk-on-off-proxy-htf`** — 指數（US30／USTEC）vs FX／金屬**同時**風險情緒代理（**非** lead-lag 滯後抄回報；**非** pair 基差 z；**非** SMT；**非** calendar-open-liq／paused）。ENABLE=false；唔問用戶。

---

## 三句

1. **0／24；`FAMILY_EXHAUSTED`；近失≈0.0613%/日 ≪0.61%。**  
2. **success_claim=false；四→五→六位未達標；雙正 e 近失＝XAU H1 BpxClear（n_is 牆）。**  
3. **下一＝`risk-on-off-proxy-htf`；ENABLE=false。**
