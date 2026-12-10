---
cursor:
  subagentId: "bc-481881a4-095d-5734-896c-9e8b84ba60b8"
---
# 百倍所需厚邊搜尋 — rollover-liquidity-htf — 2026-12-10

整理時間：2026-12-10 22:50（香港時間 UTC+8）  
Tracker：**AC-251**（父 **AC-131**）  
誰做：本機工人 `bc-481881a4-095d-5734-896c-9e8b84ba60b8` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**日曆暫停**；**session-range 暫停**；**bar-pattern 暫停**；**meanrev-stat 暫停**；**開盤缺口族暫停**；**MP_DAYTYPE_PAUSE**；**BAR_OHLC_GEOM_PAUSE**；upstream PASS_BELOW／耗盡族唔重開。  
※ 族名鎖定 **`rollover-liquidity-htf`** — **日終換倉流動性**：UTC H1∈{21,22,23}／H4 open∈{20}（冬令 broker pin 22:00 UTC；夏令 21:00；**≠** event-window {7,8,12,14,18,19}／LN–NY overlap [13,17)）；quiet 基線＝Asia overnight H1∈[0,6)／H4∈{0,4}；`liq_atr=(H−L)/ATR`；`quiet_med`＝quiet 窗 rolling median；`liq_x=liq_atr/quiet_med`；`imp=(C−rl_open)/ATR`（當日首根 rollover open）；`liq_x≥LIQ_HI=0.85`∧`|imp|≥IMP_HI=0.35`×RlMin → 鎖 dir＋imp_ref → **RlClear＝imp 再擴 ≥EXT_IMP=0.25**／**RlFail＝|imp|≤IMP_FAIL=0.15 崩潰反向**／**RlBoth**（Clear 優先）；H1 RlMin=1 QuietLook=24 Fade=6 RT=48 TS=48；H4 RlMin=1 QuietLook=12 Fade=3 RT=18 TS=18；**≠ event-window**；**≠ session-overlap**；**≠ SESSION_RANGE**；**≠ holding-cost-wall**；**≠ BAR_OHLC_GEOM**；**≠** bar／calendar／paused。  
期望≠保證。

能力對齊：四位→五位→六位；24h 專家；$10k→$20–30萬／VPS三年；未過閘唔報已成。

上游：event-window-liquidity 0／24 → `FAMILY_EXHAUSTED`（近失≈0.059%/日）→ 本族。

---

## 一句

**族 `rollover-liquidity-htf`（日終換倉 21–23 UTC；liq_x≥0.85 ∧ |imp|≥0.35 ×RlMin → RlClear／RlFail／RlBoth；H1 Min=1 Look=24；H4 Min=1 Look=12；中低頻；≠ event-window／session-overlap／session-range／HCW／bar OHLC／paused；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。主因失敗標籤＝n_is=24＋e_is_nonpos=17＋e_oos_nonpos=13。近失正 OOS 代理≈0.0492%/日（XAUUSD H1 RlFail；n_is=84；e_is＜0；唔准入）≪0.61%。結構最近閘＝XAUUSD H1 RlClear（n_is=23；雙正 e；只差 n_is；代理≈0.0028%/日；唔准入）。另有 XAU H4 RlBoth（n_is=51；雙正 e；n_is＋is_ratio；代理≈0.0176%/日）。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`asia-london-handoff-htf`（亞歐交接流動性；≠ rollover／event-window／session-overlap／SESSION_RANGE／HCW／BAR_OHLC／paused）。**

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
| R13+ | **BAR_OHLC_GEOM_PAUSE**；禁重開耗盡／PASS_BELOW／HCW／session-overlap／event-window | **守** |
| 能力 | 四位→五位→六位；24h 專家；$10k→$20–30萬 | **對齊**（0 過閘；唔報達標） |

---

## 1）已耗盡／暫停（本輪唔重開）

上游至 event-window 全表維持；**BAR_OHLC_GEOM_PAUSE**／**SESSION_RANGE_PAUSE** 維持。

| 族／實驗 | 狀態 |
|---|---|
| 上游至 path／CLV／BD／WA／OL／SB／RR | **BAR_OHLC_GEOM_PAUSE**／各 `FAMILY_EXHAUSTED` |
| holding-cost-wall | **1／24 → `PASS_BELOW_0P61`**（唔重開） |
| session-overlap-liquidity | **0／24 → `FAMILY_EXHAUSTED`**（唔重開） |
| event-window-liquidity | **0／24 → `FAMILY_EXHAUSTED`**（唔重開） |
| 開盤缺口族／session-range／bar／meanrev／MP 日型 | **各暫停維持** |
| acceptance-rejection 等 PASS_BELOW | **唔重開** |
| **本輪** `rollover-liquidity-htf` | **0／24 → `FAMILY_EXHAUSTED`** |

---

## 2）機制（跑前鎖）

日終換倉＝FX swap／rollover 窗（冬令 22:00 UTC pin；夏令 21:00）；quiet＝Asia overnight 對照。  
`liq_x`＝當根活動／Asia quiet 中位（**唔**用 session HH/LL 突破；**唔**用 event／overlap 小時包）；`imp`＝相對當日首根 rollover open 嘅 ATR 位移。  
結構校準：EURUSD H1 rollover vs Asia liq_x p50≈0.62、|imp| p50≈0.21；**LIQ_HI=0.85**∧**IMP_HI=0.35**∧**RlMin=1** → arms_at_min≈123（中低頻；沿用 event/overlap 嘅 1.35／0.55 會餓死）。非 OOS 調。

---

## 3）宣告

4 市 × {H1,H4} × {RlFail,RlClear,RlBoth}＝**24**；cost×1.5；oil_mass=0。

---

## 4）結果（cost×1.5）

過閘 **0／24**。失敗標籤：n_is=24；e_is_nonpos=17；e_oos_nonpos=13；is_ratio=10；oos_keep=3；e_is_knife=2。

| cell | n_is | e_is | e_oos | 代理%/日 | 備註 |
|---|---:|---:|---:|---:|---|
| XAUUSD H1 RlFail | 84 | −0.149 | +0.241 | **0.0492** | 正 OOS 近失代理；**e_is＜0**；唔准入 |
| XAUUSD H4 RlBoth | 51 | +0.056 | +0.232 | 0.0176 | 雙正 e；n_is＋is_ratio；唔准入 |
| XAUUSD H1 RlClear | 23 | +0.088 | +0.068 | 0.0028 | 雙正 e；**只差 n_is**；結構最近；唔准入 |
| EURUSD H4 RlClear | 2 | +0.260 | +0.930 | 0.0114 | 雙正 e；樣本極稀；唔准入 |
| EUR／GBP／XAG 多數 | — | ≤0 為主 | ≤0 為主 | — | e 非正／樣本牆主導 |

距目標：近失代理相對 0.61% ≈**12.4×**；相對 W33 仍 ≈**7.22×**（能力缺口未補）。有少量雙正 e 但全卡 n_is。`success_claim_3y_100x=false`。

---

## 5）判定

IS-stable **0／24** → **`FAMILY_EXHAUSTED`**。  
唔加格／放寬／改 knobs／重開 SESSION_RANGE／BAR_OHLC／HCW／session-overlap／event-window／耗盡系。  
日終換倉流動性有近失雙正 e 但樣本牆＋日率代理遠低目標 → **換下一最短非暫停機制層**。

---

## 6）證據

- Repo：`research/evidence/thick_edge_rollover_liquidity_htf_2026_12_10/`
- 跑日誌：`research/evidence/thick_edge_rollover_liquidity_htf_2026_12_10_run.log`
- 模組：`lib/a6research/rollover_liquidity_htf_{v1,strats_v1}.py`
- Runner：`lib/a6research/scripts/run_rollover_liquidity_htf_v1.py`
- 生成器：`lib/a6research/scripts/_gen_rollover_from_event_window.py`
- 探針：`lib/a6research/scripts/_probe_rl_freq.py`
- 分支：`cursor/rollover-liquidity-htf-60b8` @ `C:\workspace\a6cow`
- 全文：`docs/rollover-liquidity-htf-2026-12-10.md`（repo）

---

## 7）下一族

**`asia-london-handoff-htf`** — 亞歐交接流動性（≠ rollover／event-window／session-overlap／SESSION_RANGE／holding-cost-wall／BAR_OHLC／paused）。ENABLE=false；唔問用戶。

---

## 三句

1. **0／24；`FAMILY_EXHAUSTED`；近失≈0.0492%/日 ≪0.61%。**  
2. **success_claim=false；四→五→六位未達標；雙正 e 仍卡樣本牆。**  
3. **下一＝`asia-london-handoff-htf`；ENABLE=false。**
