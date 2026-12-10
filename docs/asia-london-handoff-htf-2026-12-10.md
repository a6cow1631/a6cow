---
cursor:
  subagentId: "bc-02c8ec51-713d-5eae-9668-08a68c3b0077"
---
# 百倍所需厚邊搜尋 — asia-london-handoff-htf — 2026-12-10

整理時間：2026-12-10 22:55（香港時間 UTC+8）  
Tracker：**AC-252**（父 **AC-131**）  
誰做：本機工人 `bc-02c8ec51-713d-5eae-9668-08a68c3b0077` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**日曆暫停**；**session-range 暫停**；**bar-pattern 暫停**；**meanrev-stat 暫停**；**開盤缺口族暫停**；**MP_DAYTYPE_PAUSE**；**BAR_OHLC_GEOM_PAUSE**；upstream PASS_BELOW／耗盡族唔重開。  
※ 族名鎖定 **`asia-london-handoff-htf`** — **亞歐交接流動性**：UTC H1∈{6,7,8,9}／H4 open∈{4,8}（連續 Asia→London 庫存交接；**≠** event 離散 {7,8,12,14,18,19}／LN–NY overlap [13,17)／rollover {21,22,23}）；quiet 基線＝deep Asia H1∈[0,6)／H4∈{0,20}；`liq_atr=(H−L)/ATR`；`quiet_med`＝quiet 窗 rolling median；`liq_x=liq_atr/quiet_med`；`imp=(C−alh_open)/ATR`（當日首根 handoff open）；`liq_x≥LIQ_HI=1.35`∧`|imp|≥IMP_HI=0.55`×AlhMin → 鎖 dir＋imp_ref → **AlhClear＝imp 再擴 ≥EXT_IMP=0.25**／**AlhFail＝|imp|≤IMP_FAIL=0.15 崩潰反向**／**AlhBoth**（Clear 優先）；H1 AlhMin=1 QuietLook=24 Fade=6 RT=48 TS=48；H4 AlhMin=1 QuietLook=12 Fade=3 RT=18 TS=18；**≠ rollover**；**≠ event-window**；**≠ session-overlap**；**≠ SESSION_RANGE**；**≠ holding-cost-wall**；**≠ BAR_OHLC_GEOM**；**≠** bar／calendar／paused。  
期望≠保證。

能力對齊：四位→五位→六位；24h 專家；$10k→$20–30萬／VPS三年；未過閘唔報已成。

上游：rollover-liquidity 0／24 → `FAMILY_EXHAUSTED`（近失≈0.049%/日）→ 本族。

---

## 一句

**族 `asia-london-handoff-htf`（亞歐交接 H1∈{6,7,8,9}；liq_x≥1.35 ∧ |imp|≥0.55 ×AlhMin → AlhClear／AlhFail／AlhBoth；H1 Min=1 Look=24；H4 Min=1 Look=12；中低頻；≠ rollover／event-window／session-overlap／session-range／HCW／bar OHLC／paused；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。主因失敗標籤＝e_is_nonpos=21＋e_oos_nonpos=18＋n_is=16。近失正 OOS 代理≈0.0382%/日（XAUUSD H1 AlhFail；n_is=109；e_is＜0；唔准入）≪0.61%。雙正 e＝XAGUSD H1 AlhClear（n_is=57；只差 n_is；代理≈0.0202%/日）＋XAUUSD H4 AlhClear（n_is=21；只差 n_is；代理≈0.0162%/日）；唔准入。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`london-fix-liquidity-htf`（倫敦定盤流動性；≠ asia-london-handoff／rollover／event-window／session-overlap／SESSION_RANGE／HCW／BAR_OHLC／paused）。**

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
| R13+ | **BAR_OHLC_GEOM_PAUSE**；禁重開耗盡／PASS_BELOW／HCW／session-overlap／event-window／rollover | **守** |
| 能力 | 四位→五位→六位；24h 專家；$10k→$20–30萬 | **對齊**（0 過閘；唔報達標） |

---

## 1）已耗盡／暫停（本輪唔重開）

上游至 rollover 全表維持；**BAR_OHLC_GEOM_PAUSE**／**SESSION_RANGE_PAUSE** 維持。

| 族／實驗 | 狀態 |
|---|---|
| 上游至 path／CLV／BD／WA／OL／SB／RR | **BAR_OHLC_GEOM_PAUSE**／各 `FAMILY_EXHAUSTED` |
| holding-cost-wall | **1／24 → `PASS_BELOW_0P61`**（唔重開） |
| session-overlap-liquidity | **0／24 → `FAMILY_EXHAUSTED`**（唔重開） |
| event-window-liquidity | **0／24 → `FAMILY_EXHAUSTED`**（唔重開） |
| rollover-liquidity | **0／24 → `FAMILY_EXHAUSTED`**（唔重開） |
| 開盤缺口族／session-range／bar／meanrev／MP 日型 | **各暫停維持** |
| acceptance-rejection 等 PASS_BELOW | **唔重開** |
| **本輪** `asia-london-handoff-htf` | **0／24 → `FAMILY_EXHAUSTED`** |

---

## 2）機制（跑前鎖）

亞歐交接＝Asia 庫存交畀 London dealers 嘅連續流動性增厚窗（UTC 06–09）；quiet＝deep Asia overnight 對照。  
`liq_x`＝當根活動／Asia quiet 中位（**唔**用 session HH/LL 突破；**唔**用 event 離散包／LN–NY overlap／rollover）；`imp`＝相對當日首根 handoff open 嘅 ATR 位移。  
結構校準：EURUSD H1 handoff vs Asia liq_x p50≈1.88、|imp| p50≈0.89；**LIQ_HI=1.35**∧**IMP_HI=0.55**∧**AlhMin=1** → arms_at_min≈403（中低頻；p85 會餓死≈62）。非 OOS 調。

---

## 3）宣告

4 市 × {H1,H4} × {AlhFail,AlhClear,AlhBoth}＝**24**；cost×1.5；oil_mass=0。

---

## 4）結果（cost×1.5）

過閘 **0／24**。失敗標籤：e_is_nonpos=21；e_oos_nonpos=18；n_is=16；is_ratio=4；oos_keep=1。

| cell | n_is | e_is | e_oos | 代理%/日 | 備註 |
|---|---:|---:|---:|---:|---|
| XAUUSD H1 AlhFail | 109 | −0.196 | +0.167 | **0.0382** | 正 OOS 近失代理；**e_is＜0**；唔准入 |
| XAGUSD H4 AlhClear | 27 | −0.173 | +0.774 | 0.0362 | 正 OOS；e_is＜0；唔准入 |
| XAGUSD H1 AlhClear | 57 | +0.117 | +0.144 | 0.0202 | 雙正 e；**只差 n_is**；唔准入 |
| XAUUSD H4 AlhClear | 21 | +0.418 | +0.695 | 0.0162 | 雙正 e；只差 n_is；結構近閘；唔准入 |
| EUR／GBP 全格 | — | ≤0 | ≤0 | — | e 非正主導 |

距目標：近失代理相對 0.61% ≈**16.0×**；相對 W33 仍 ≈**7.22×**（能力缺口未補）。有雙正 e 但全卡 n_is。`success_claim_3y_100x=false`。

---

## 5）判定

IS-stable **0／24** → **`FAMILY_EXHAUSTED`**。  
唔加格／放寬／改 knobs／重開 SESSION_RANGE／BAR_OHLC／HCW／session-overlap／event-window／rollover／耗盡系。  
亞歐交接流動性有雙正 e 近閘但樣本牆＋日率代理遠低目標 → **換下一最短非暫停機制層**。

---

## 6）證據

- Repo：`research/evidence/thick_edge_asia_london_handoff_htf_2026_12_10/`
- 跑日誌：`research/evidence/thick_edge_asia_london_handoff_htf_2026_12_10_run.log`
- 模組：`lib/a6research/asia_london_handoff_htf_{v1,strats_v1}.py`
- Runner：`lib/a6research/scripts/run_asia_london_handoff_htf_v1.py`
- 生成器：`lib/a6research/scripts/_gen_asia_london_from_rollover.py`
- 探針：`lib/a6research/scripts/_probe_alh_freq.py`
- 分支：`cursor/asia-london-handoff-htf-0077` @ `C:\workspace\a6cow`
- 全文：`docs/asia-london-handoff-htf-2026-12-10.md`（repo）

---

## 7）下一族

**`london-fix-liquidity-htf`** — 倫敦定盤流動性（≠ asia-london-handoff／rollover／event-window／session-overlap／SESSION_RANGE／holding-cost-wall／BAR_OHLC／paused）。ENABLE=false；唔問用戶。

---

## 三句

1. **0／24；`FAMILY_EXHAUSTED`；近失≈0.0382%/日 ≪0.61%。**  
2. **success_claim=false；四→五→六位未達標；雙正 e 仍卡樣本牆。**  
3. **下一＝`london-fix-liquidity-htf`；ENABLE=false。**
