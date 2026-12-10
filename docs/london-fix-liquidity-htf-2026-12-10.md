# 百倍所需厚邊搜尋 — london-fix-liquidity-htf — 2026-12-10

整理時間：2026-12-10 22:40（香港時間 UTC+8）  
Tracker：**AC-253**（父 **AC-131**）  
誰做：本機工人 `bc-84990b45-f37f-53c6-8971-a3d4036eca3d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**日曆暫停**；**session-range 暫停**；**bar-pattern 暫停**；**meanrev-stat 暫停**；**開盤缺口族暫停**；**MP_DAYTYPE_PAUSE**；**BAR_OHLC_GEOM_PAUSE**；upstream PASS_BELOW／耗盡族唔重開。  
※ 族名鎖定 **`london-fix-liquidity-htf`** — **倫敦定盤流動性**：UTC H1∈{15,16}／H4 open∈{16}（WM/Reuters 4pm 定盤帶；含 GMT 16:00／BST 15:00＋LBMA PM 鄰接；**≠** 連續 LN–NY overlap {13,14,15,16}／Asia→London handoff {6,7,8,9}／event 離散 {7,8,12,14,18,19}／rollover {21,22,23}）；quiet 基線＝mid-London pre-fix H1∈{10,11,12,13}／H4∈{8}；`liq_atr=(H−L)/ATR`；`quiet_med`＝quiet 窗 rolling median；`liq_x=liq_atr/quiet_med`；`imp=(C−lfx_open)/ATR`（當日首根 fix open）；`liq_x≥LIQ_HI=0.85`∧`|imp|≥IMP_HI=0.60`×LfxMin → 鎖 dir＋imp_ref → **LfxClear＝imp 再擴 ≥EXT_IMP=0.25**／**LfxFail＝|imp|≤IMP_FAIL=0.15 崩潰反向**／**LfxBoth**（Clear 優先）；H1 LfxMin=1 QuietLook=24 Fade=6 RT=48 TS=48；H4 LfxMin=1 QuietLook=12 Fade=3 RT=18 TS=18；**≠ asia-london-handoff**；**≠ rollover**；**≠ event-window**；**≠ session-overlap**；**≠ SESSION_RANGE**；**≠ holding-cost-wall**；**≠ BAR_OHLC_GEOM**；**≠** bar／calendar／paused。  
期望≠保證。

能力對齊：四位→五位→六位；24h 專家；$10k→$20–30萬／VPS三年；未過閘唔報已成。

上游：asia-london-handoff 0／24 → `FAMILY_EXHAUSTED`（近失≈0.038%/日）→ 本族。

---

## 一句

**族 `london-fix-liquidity-htf`（倫敦定盤 H1∈{15,16}；liq_x≥0.85 ∧ |imp|≥0.60 ×LfxMin → LfxClear／LfxFail／LfxBoth；H1 Min=1 Look=24；H4 Min=1 Look=12；中低頻；≠ asia-london-handoff／rollover／event-window／session-overlap／session-range／HCW／bar OHLC／paused；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。主因失敗標籤＝n_is=24＋e_oos_nonpos=21＋e_is_nonpos=15。近失正 OOS 代理≈0.0420%/日（XAUUSD H1 LfxClear；n_is=23；e_is＜0；唔准入）≪0.61%。零雙正 e 格。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`week-open-liquidity-htf`（週開流動性；≠ london-fix／asia-london-handoff／rollover／event-window／session-overlap／SESSION_RANGE／HCW／BAR_OHLC／paused）。**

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
| R13+ | **BAR_OHLC_GEOM_PAUSE**；禁重開耗盡／PASS_BELOW／HCW／session-overlap／event-window／rollover／asia-london-handoff | **守** |
| 能力 | 四位→五位→六位；24h 專家；$10k→$20–30萬 | **對齊**（0 過閘；唔報達標） |

---

## 1）已耗盡／暫停（本輪唔重開）

上游至 asia-london-handoff 全表維持；**BAR_OHLC_GEOM_PAUSE**／**SESSION_RANGE_PAUSE** 維持。

| 族／實驗 | 狀態 |
|---|---|
| 上游至 path／CLV／BD／WA／OL／SB／RR | **BAR_OHLC_GEOM_PAUSE**／各 `FAMILY_EXHAUSTED` |
| holding-cost-wall | **1／24 → `PASS_BELOW_0P61`**（唔重開） |
| session-overlap-liquidity | **0／24 → `FAMILY_EXHAUSTED`**（唔重開） |
| event-window-liquidity | **0／24 → `FAMILY_EXHAUSTED`**（唔重開） |
| rollover-liquidity | **0／24 → `FAMILY_EXHAUSTED`**（唔重開） |
| asia-london-handoff | **0／24 → `FAMILY_EXHAUSTED`**（唔重開） |
| 開盤缺口族／session-range／bar／meanrev／MP 日型 | **各暫停維持** |
| acceptance-rejection 等 PASS_BELOW | **唔重開** |
| **本輪** `london-fix-liquidity-htf` | **0／24 → `FAMILY_EXHAUSTED`** |

---

## 2）機制（跑前鎖）

倫敦定盤＝WM/Reuters 4pm（＋LBMA PM 鄰接）嘅離散厚流動性窗；quiet＝mid-London 定盤前對照（唔用 Asia overnight，避免同 handoff 撞基線）。  
`liq_x`＝當根活動／pre-fix 中位（**唔**用 session HH/LL 突破；**唔**用連續 LN–NY overlap 全包；**唔**用 handoff／event／rollover）；`imp`＝相對當日首根 fix open 嘅 ATR 位移。  
結構校準：EURUSD H1 fix vs mid-London quiet liq_x p50≈0.86、|imp| p50≈0.61；**LIQ_HI=0.85**∧**IMP_HI=0.60**∧**LfxMin=1** → arms_at_min≈191（中低頻；p85 會餓死≈46）。非 OOS 調。

---

## 3）宣告

4 市 × {H1,H4} × {LfxFail,LfxClear,LfxBoth}＝**24**；cost×1.5；oil_mass=0。

---

## 4）結果（cost×1.5）

過閘 **0／24**。失敗標籤：n_is=24；e_oos_nonpos=21；e_is_nonpos=15；oos_keep=9；is_ratio=3；e_is_knife=1。

| cell | n_is | e_is | e_oos | 代理%/日 | 備註 |
|---|---:|---:|---:|---:|---|
| XAUUSD H1 LfxClear | 23 | −0.027 | +0.513 | **0.0420** | 正 OOS 近失代理；**e_is＜0**；唔准入 |
| GBPUSD H4 LfxFail | 40 | −0.203 | +0.312 | 0.0402 | 正 OOS；e_is＜0；唔准入 |
| GBPUSD H4 LfxBoth | 40 | −0.203 | +0.170 | 0.0218 | 正 OOS；e_is＜0；唔准入 |
| 其餘格 | — | 多≤0 | 多≤0 | — | n_is 牆＋e 非正主導 |

距目標：近失代理相對 0.61% ≈**14.6×**；相對 W33 仍 ≈**7.22×**（能力缺口未補）。零雙正 e。`success_claim_3y_100x=false`。

---

## 5）判定

IS-stable **0／24** → **`FAMILY_EXHAUSTED`**。  
唔加格／放寬／改 knobs／重開 SESSION_RANGE／BAR_OHLC／HCW／session-overlap／event-window／rollover／asia-london-handoff／耗盡系。  
倫敦定盤流動性無雙正 e；近失代理仍遠低目標 → **換下一最短非暫停機制層**。

---

## 6）證據

- Repo：`research/evidence/thick_edge_london_fix_liquidity_htf_2026_12_10/`
- 跑日誌：`research/evidence/thick_edge_london_fix_liquidity_htf_2026_12_10_run.log`
- 模組：`lib/a6research/london_fix_liquidity_htf_{v1,strats_v1}.py`
- Runner：`lib/a6research/scripts/run_london_fix_liquidity_htf_v1.py`
- 生成器：`lib/a6research/scripts/_gen_london_fix_from_asia_london.py`
- 探針：`lib/a6research/scripts/_probe_lfx_freq.py`
- 分支：`cursor/london-fix-liquidity-htf-ca3d` @ `C:\workspace\a6cow`
- 全文：`docs/london-fix-liquidity-htf-2026-12-10.md`（repo）

---

## 7）下一族

**`week-open-liquidity-htf`** — 週開流動性（≠ london-fix／asia-london-handoff／rollover／event-window／session-overlap／SESSION_RANGE／holding-cost-wall／BAR_OHLC／paused）。ENABLE=false；唔問用戶。

---

## 三句

1. **0／24；`FAMILY_EXHAUSTED`；近失≈0.0420%/日 ≪0.61%。**  
2. **success_claim=false；四→五→六位未達標；零雙正 e。**  
3. **下一＝`week-open-liquidity-htf`；ENABLE=false。**
