---
cursor:
  subagentId: "bc-3ed8b05b-12a7-5fb7-ae94-d2a63b584530"
---

# 百倍所需厚邊搜尋 — range-return-trend-htf — 2026-12-10

整理時間：2026-12-10 22:05（香港時間 UTC+8）  
Tracker：**AC-247**（父 **AC-131**）  
誰做：本機工人 `bc-3ed8b05b-12a7-5fb7-ae94-d2a63b584530` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**日曆暫停**；**session-range 暫停**；**bar-pattern 暫停**；**meanrev-stat 暫停**；**開盤缺口族暫停**；**MP_DAYTYPE_PAUSE**；**signed-body／open-location／wick-asymmetry／body-dominance／close-location／path-efficiency／volatility-compression 等耗盡唔重開**；**acceptance-rejection 等 PASS_BELOW 唔重開**。  
※ 族名鎖定 **`range-return-trend-htf`** — **區間歸一收盤回報 RR**：`RR=(C−C_prev)/(H−L)`；`mean_rr=SMA(RR,8)` ≥0.22／≤−0.23 連續 RrMin → 鎖 RR 方向＋BOX_N → **RrWith＝方向箱外 EXT_MIN·ATR 收盤延續**／**RrFade＝mean_rr 落入 near-zero（≤+0.05／≥−0.05）反向**／**RrBoth**（With 優先）；H1 RrMin=4 Box=12 Fade=6 RT=48；H4 RrMin=3 Box=6 Fade=3 RT=18；ext=0.20·ATR；**≠ signed-body** (C−O)/(H−L)；**≠ open-location OL**；**≠ close-location CLV**；**≠ body-dominance** |C−O|/(H−L)；**≠ wick-asymmetry**；**≠ path-efficiency**；**≠ Kaufman ER**；**≠** bar／session-range／paused。  
期望≠保證。

能力對齊：四位→五位→六位；24h 專家；$10k→$20–30萬／VPS三年；未過閘唔報已成。

上游：signed-body 0／24 → `FAMILY_EXHAUSTED`（近失≈0.037%/日）→ 本族。

---

## 一句

**族 `range-return-trend-htf`（mean-RR=SMA((C−C_prev)/(H−L),8)≥0.22/≤−0.23 ×RrMin → 鎖 dir＋BOX → RrWith WITH／RrFade near-zero 崩潰／RrBoth；ext=0.20·ATR；H1 RrMin=4 Box=12 Fade=6 RT=48；H4 RrMin=3 Box=6 Fade=3 RT=18；中低頻；≠ SB (C−O)／OL／CLV／BD／WA／PE／Kaufman／MQ／vol-compression／paused；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。主因失敗標籤＝e_oos_nonpos=20＋e_is_nonpos=17＋n_is=16。近失正 OOS 代理≈0.0474%/日（GBPUSD H1 RrWith；n_is=92；e_is＜0；唔准入）≪0.61%。雙正 e 近閘＝XAUUSD H1 RrWith（n_is=109；e_is=+0.288；e_oos=+0.075；oos_keep=0.261＜0.5；代理≈0.0224%/日；唔准入）。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`holding-cost-wall-htf`（跳離單 bar OHLC 幾何微變）。**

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
| R13+ | 禁重開耗盡／PASS_BELOW／SB／OL／BD／CLV／WA／PE／vol-comp 等 | **守** |
| 能力 | 四位→五位→六位；24h 專家；$10k→$20–30萬 | **對齊**（0 過閘；唔報達標） |

---

## 1）已耗盡／暫停（本輪唔重開）

上游至 signed-body 全表維持；**本輪** `range-return-trend-htf` → **0／24 `FAMILY_EXHAUSTED`**。

| 族／實驗 | 狀態 |
|---|---|
| 上游至 path-efficiency／vol-compression／acceptance-rejection | 見 OL／wick／CLV 文 §1 |
| `open-location-trend-htf` | **0／24 → `FAMILY_EXHAUSTED`** |
| `wick-asymmetry-trend-htf` | **0／24 → `FAMILY_EXHAUSTED`** |
| `body-dominance-trend-htf` | **0／24 → `FAMILY_EXHAUSTED`** |
| `close-location-trend-htf` | **0／24 → `FAMILY_EXHAUSTED`** |
| `signed-body-trend-htf` | **0／24 → `FAMILY_EXHAUSTED`** |
| 開盤缺口族／session-range／bar／meanrev／MP 日型 | **各暫停維持** |
| **本輪** `range-return-trend-htf` | **0／24 → `FAMILY_EXHAUSTED`** |

---

## 2）機制（跑前鎖）

`RR=(C−C_prev)/(H−L)`；SMA(RR,8) → ≥0.22／≤−0.23 ×RrMin → 鎖 dir＋BOX → EXT WITH／near-zero FADE。  
結構校準：EURUSD H1 look=8 分位 p90≈0.2160／p10≈−0.2341 → **HI=0.22／LO=−0.23**（arms_at_min≈150；非 OOS 調）。FadeHi/Lo=−0.05／+0.05。  
※ 用跨 bar 收盤差；**≠** `(C−O)/(H−L)` signed-body。

---

## 3）宣告

4 市 × {H1,H4} × {RrFade,RrWith,RrBoth}＝**24**；cost×1.5；oil_mass=0。

---

## 4）結果（cost×1.5）

過閘 **0／24**。失敗標籤：e_oos_nonpos=20；e_is_nonpos=17；n_is=16；oos_keep=6；is_ratio=2。

| cell | n_is | e_is | e_oos | 代理%/日 | 備註 |
|---|---:|---:|---:|---:|---|
| GBPUSD H1 RrWith | 92 | −0.121 | +0.184 | **0.0474** | 最佳正 OOS 代理；n_is＋e_is＋is_ratio；唔准入 |
| XAUUSD H1 RrWith | 109 | +0.288 | +0.075 | 0.0224 | **雙正 e**；oos_keep=0.261＜0.5；唔准入 |
| XAUUSD H4 RrWith | 65 | +0.066 | +0.042 | 0.0063 | 雙正 e；n_is＜100；唔准入 |
| EURUSD H4 RrWith | 27 | −0.206 | +0.470 | 0.0460 | n_is＋e_is＋is_ratio；唔准入 |

距目標：相對近失 ≈**12.9×**；相對 W33 仍 ≈**7.22×**。`success_claim_3y_100x=false`。

---

## 5）判定

IS-stable **0／24** → **`FAMILY_EXHAUSTED`**。唔加格／放寬／改 knobs／重開耗盡系。  
單 bar OHLC 幾何微變層（OL→CLV→BD→WA→SB→RR）連續遠低於 0.61%/日 → **跳離**。

---

## 6）證據

- Repo：`research/evidence/thick_edge_range_return_trend_htf_2026_12_10/`
- 跑日誌：`research/evidence/thick_edge_range_return_trend_htf_2026_12_10_run.log`
- 模組：`lib/a6research/range_return_trend_htf_{v1,strats_v1}.py`
- Runner：`lib/a6research/scripts/run_range_return_trend_htf_v1.py`
- 生成器：`lib/a6research/scripts/_gen_range_return_from_signed_body.py`
- 探針：`lib/a6research/scripts/_probe_rr_freq.py`
- 分支：`cursor/range-return-trend-htf-4530` @ `C:\workspace\a6cow`
- 全文：`docs/range-return-trend-htf-2026-12-10.md`（repo）

---

## 7）下一族

**`holding-cost-wall-htf`** — 持倉成本牆／非單 bar OHLC 幾何（跨市流動性／事件窗口等同層備選）；≠ range-return／SB／OL／CLV／BD／WA／PE／paused。ENABLE=false；唔問用戶。

---

## 三句

1. **0／24；`FAMILY_EXHAUSTED`；近失≈0.0474%/日 ≪0.61%。**  
2. **success_claim=false；四→五→六位未達標；雙正 e 仍遠低閘。**  
3. **下一＝`holding-cost-wall-htf`（跳離單 bar OHLC）；ENABLE=false。**
