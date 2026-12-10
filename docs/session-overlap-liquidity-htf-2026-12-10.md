# 百倍所需厚邊搜尋 — session-overlap-liquidity-htf — 2026-12-10

整理時間：2026-12-10 22:20（香港時間 UTC+8）  
Tracker：**AC-249**（父 **AC-131**）  
誰做：本機工人 `bc-6286331a-1c42-5af8-ba60-04e6df722414` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**日曆暫停**；**session-range 暫停**；**bar-pattern 暫停**；**meanrev-stat 暫停**；**開盤缺口族暫停**；**MP_DAYTYPE_PAUSE**；**BAR_OHLC_GEOM_PAUSE**；upstream PASS_BELOW／耗盡族唔重開。  
※ 族名鎖定 **`session-overlap-liquidity-htf`** — **時段重疊流動性**：London–NY overlap UTC H1∈[13,17)／H4 open∈{12,16}；Asia thin H1∈[0,7)／H4∈{0,4}；`liq_atr=(H−L)/ATR`；`thin_med`＝thin 窗 rolling median；`liq_x=liq_atr/thin_med`；`imp=(C−ov_open)/ATR`（當日首根 overlap open）；`liq_x≥LIQ_HI=1.35`∧`|imp|≥IMP_HI=0.55`×SolMin → 鎖 dir＋imp_ref → **SolClear＝imp 再擴 ≥EXT_IMP=0.25**／**SolFail＝|imp|≤IMP_FAIL=0.15 崩潰反向**／**SolBoth**（Clear 優先）；H1 SolMin=2 ThinLook=24 Fade=6 RT=48 TS=48；H4 SolMin=1 ThinLook=12 Fade=3 RT=18 TS=18；**≠ SESSION_RANGE 區間突破**；**≠ session-ORB**；**≠ holding-cost-wall**；**≠ BAR_OHLC_GEOM**；**≠** bar／calendar／paused。  
期望≠保證。

能力對齊：四位→五位→六位；24h 專家；$10k→$20–30萬／VPS三年；未過閘唔報已成。

上游：holding-cost-wall 1／24 → `PASS_BELOW_0P61`（≈0.064%/日）→ 本族。

---

## 一句

**族 `session-overlap-liquidity-htf`（LN–NY overlap；liq_x≥1.35 ∧ |imp|≥0.55 ×SolMin → SolClear／SolFail／SolBoth；H1 Min=2 Look=24；H4 Min=1 Look=12；中低頻；≠ session-range／ORB／HCW／bar OHLC／paused；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。主因失敗標籤＝n_is=21＋e_oos_nonpos=18＋e_is_nonpos=16。近失正 OOS 代理≈0.0302%/日（XAUUSD H4 SolClear；n_is=39；雙正 e；唔准入）≪0.61%。結構最近閘＝XAUUSD H4 SolBoth（n_is=92；e_is=+0.137；e_oos=+0.120；oos_keepOK；只差 n_is；代理≈0.0246%/日；唔准入）。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`event-window-liquidity-htf`（事件窗口流動性；≠ session-overlap／session-range／HCW／bar OHLC）。**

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
| R13+ | **BAR_OHLC_GEOM_PAUSE**；禁重開耗盡／PASS_BELOW／HCW | **守** |
| 能力 | 四位→五位→六位；24h 專家；$10k→$20–30萬 | **對齊**（0 過閘；唔報達標） |

---

## 1）已耗盡／暫停（本輪唔重開）

上游至 holding-cost-wall 全表維持；**BAR_OHLC_GEOM_PAUSE**／**SESSION_RANGE_PAUSE** 維持。

| 族／實驗 | 狀態 |
|---|---|
| 上游至 path／CLV／BD／WA／OL／SB／RR | **BAR_OHLC_GEOM_PAUSE**／各 `FAMILY_EXHAUSTED` |
| holding-cost-wall | **1／24 → `PASS_BELOW_0P61`**（唔重開） |
| 開盤缺口族／session-range／bar／meanrev／MP 日型 | **各暫停維持** |
| acceptance-rejection 等 PASS_BELOW | **唔重開** |
| **本輪** `session-overlap-liquidity-htf` | **0／24 → `FAMILY_EXHAUSTED`** |

---

## 2）機制（跑前鎖）

London–NY overlap＝FX 最厚流動性窗；Asia＝thin 對照。  
`liq_x`＝當根活動／thin 中位（**唔**用 session HH/LL 突破）；`imp`＝相對當日首根 overlap open 嘅 ATR 位移。  
結構校準：EURUSD H1 overlap liq_x p50≈1.57、|imp| p50≈0.86；**LIQ_HI=1.35**∧**IMP_HI=0.55** → arms_at_min≈161（中低頻；p85 會餓死只≈3 arms）。非 OOS 調。

---

## 3）宣告

4 市 × {H1,H4} × {SolFail,SolClear,SolBoth}＝**24**；cost×1.5；oil_mass=0。

---

## 4）結果（cost×1.5）

過閘 **0／24**。失敗標籤：n_is=21；e_oos_nonpos=18；e_is_nonpos=16；oos_keep=5；is_ratio=3。

| cell | n_is | e_is | e_oos | 代理%/日 | 備註 |
|---|---:|---:|---:|---:|---|
| XAUUSD H4 SolClear | 39 | +0.332 | +0.469 | **0.0302** | 雙正 e；**只差 n_is**；近失代理（唔准入） |
| XAUUSD H4 SolBoth | 92 | +0.137 | +0.120 | 0.0246 | 雙正 e；只差 n_is；唔准入 |
| XAGUSD H4 SolClear | 29 | +0.270 | +0.355 | 0.0228 | 雙正 e；n_is；唔准入 |
| EUR／GBP 全格 | — | ≤0 為主 | ≤0 為主 | — | e 非正主導 |

距目標：近失代理相對 0.61% ≈**20.2×**；相對 W33 仍 ≈**7.22×**（能力缺口未補）。`success_claim_3y_100x=false`。

---

## 5）判定

IS-stable **0／24** → **`FAMILY_EXHAUSTED`**。  
唔加格／放寬／改 knobs／重開 SESSION_RANGE／BAR_OHLC／HCW／耗盡系。  
時段重疊流動性有近失雙正 e 但樣本牆＋日率代理遠低目標 → **換下一最短非暫停機制層**。

---

## 6）證據

- Repo：`research/evidence/thick_edge_session_overlap_liquidity_htf_2026_12_10/`
- 跑日誌：`research/evidence/thick_edge_session_overlap_liquidity_htf_2026_12_10_run.log`
- 模組：`lib/a6research/session_overlap_liquidity_htf_{v1,strats_v1}.py`
- Runner：`lib/a6research/scripts/run_session_overlap_liquidity_htf_v1.py`
- 生成器：`lib/a6research/scripts/_gen_session_overlap_from_holding_cost.py`
- 探針：`lib/a6research/scripts/_probe_sol_freq.py`
- 分支：`cursor/session-overlap-liquidity-htf-2414` @ `C:\workspace\a6cow`
- 全文：`docs/session-overlap-liquidity-htf-2026-12-10.md`（repo）

---

## 7）下一族

**`event-window-liquidity-htf`** — 事件窗口流動性（≠ session-overlap／SESSION_RANGE／holding-cost-wall／BAR_OHLC／paused）。ENABLE=false；唔問用戶。

---

## 三句

1. **0／24；`FAMILY_EXHAUSTED`；近失≈0.0302%/日 ≪0.61%。**  
2. **success_claim=false；四→五→六位未達標；樣本牆＋邊唔夠厚。**  
3. **下一＝`event-window-liquidity-htf`；ENABLE=false。**
