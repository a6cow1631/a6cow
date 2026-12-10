---
cursor:
  subagentId: "bc-3c987397-b95f-50b2-8340-76911393ab20"
---

# 百倍所需厚邊搜尋 — open-location-trend-htf — 2026-12-10

整理時間：2026-12-10 21:55（香港時間 UTC+8）  
Tracker：**AC-245**（父 **AC-131**）  
誰做：本機工人 `bc-3c987397-b95f-50b2-8340-76911393ab20` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**日曆暫停**；**session-range 暫停**；**bar-pattern 暫停**；**meanrev-stat 暫停**；**開盤缺口族暫停**；**MP_DAYTYPE_PAUSE**；**body-dominance／close-location／path-efficiency／wick-asymmetry／volatility-compression 等耗盡唔重開**；**acceptance-rejection 等 PASS_BELOW 唔重開**。  
※ 族名鎖定 **`open-location-trend-htf`** — **開盤位置 OL**：`OL=(O−L)/(H−L)`；`mean_ol=SMA(OL,8)` ≥0.65／≤0.36 連續 OlMin → 鎖 OL 方向＋BOX_N → **OlWith＝方向箱外 EXT_MIN·ATR 收盤延續**／**OlFade＝mean_ol 落入對側 mid-band（≤0.45／≥0.55）反向**／**OlBoth**（With 優先）；H1 OlMin=4 Box=12 Fade=6 RT=48；H4 OlMin=3 Box=6 Fade=3 RT=18；ext=0.20·ATR；**≠ wick-asymmetry**（UW−LW）／(H−L)；**≠ body-dominance** |C−O|/(H−L)；**≠ close-location CLV**（C−L）/(H−L)；**≠ path-efficiency**；**≠ Kaufman ER**；**≠** bar／session-range／paused。  
期望≠保證。

能力對齊：四位→五位→六位；24h 專家；$10k→$20–30萬／VPS三年；未過閘唔報已成。

上游：wick-asymmetry 0／24 → `FAMILY_EXHAUSTED`（近失≈0.0277%/日）→ 本族。

---

## 一句

**族 `open-location-trend-htf`（mean-OL=SMA((O−L)/(H−L),8)≥0.65/≤0.36 ×OlMin → 鎖 dir＋BOX → OlWith WITH／OlFade mid-band 崩潰／OlBoth；ext=0.20·ATR；H1 OlMin=4 Box=12 Fade=6 RT=48；H4 OlMin=3 Box=6 Fade=3 RT=18；中低頻；≠ wick／BD／CLV／PE／Kaufman／MQ／vol-compression／paused；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。主因失敗標籤＝n_is=23＋e_is_nonpos=15＋e_oos_nonpos=11。近失正 OOS 代理≈0.0682%/日（XAUUSD H1 OlFade；n_is=94；is_ratio=0.557；唔准入）≪0.61%。結構最近閘＝XAUUSD H1 OlBoth（n_is=94；e_is=+0.170；e_oos=+0.120；oos_keep=0.709；is_ratio=1.41；**只差 n_is**；代理≈0.0331%/日；唔准入）。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`signed-body-trend-htf`。**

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
| R13+ | 禁重開耗盡／PASS_BELOW／BD／CLV／WA／PE／vol-comp 等 | **守** |
| 能力 | 四位→五位→六位；24h 專家；$10k→$20–30萬 | **對齊**（0 過閘；唔報達標） |

---

## 1）已耗盡／暫停（本輪唔重開）

上游至 wick-asymmetry 全表維持；**本輪** `open-location-trend-htf` → **0／24 `FAMILY_EXHAUSTED`**。

| 族／實驗 | 狀態 |
|---|---|
| 上游至 path-efficiency／vol-compression／acceptance-rejection | 見 wick／CLV 文 §1 |
| `wick-asymmetry-trend-htf` | **0／24 → `FAMILY_EXHAUSTED`** |
| `body-dominance-trend-htf` | **0／24 → `FAMILY_EXHAUSTED`** |
| `close-location-trend-htf` | **0／24 → `FAMILY_EXHAUSTED`** |
| 開盤缺口族／session-range／bar／meanrev／MP 日型 | **各暫停維持** |
| **本輪** `open-location-trend-htf` | **0／24 → `FAMILY_EXHAUSTED`** |

---

## 2）機制（跑前鎖）

`OL=(O−L)/(H−L)`；SMA(OL,8) → ≥0.65／≤0.36 ×OlMin → 鎖 dir＋BOX → EXT WITH／mid-band FADE。  
結構校準：EURUSD H1 look=8 分位 p90(|mean|)≈0.6515／p10≈0.3616 → **HI=0.65／LO=0.36**（arms_at_min≈167；非 OOS 調）。FadeHi/Lo=0.55／0.45。

---

## 3）宣告

4 市 × {H1,H4} × {OlFade,OlWith,OlBoth}＝**24**；cost×1.5；oil_mass=0。

---

## 4）結果（cost×1.5）

過閘 **0／24**。失敗標籤：n_is=23；e_is_nonpos=15；e_oos_nonpos=11；is_ratio=8；oos_keep=5。

| cell | n_is | e_is | e_oos | 代理%/日 | 備註 |
|---|---:|---:|---:|---:|---|
| XAUUSD H1 OlFade | 94 | +0.138 | +0.248 | **0.0682** | 最佳正 OOS 代理；n_is＋is_ratio；唔准入 |
| XAUUSD H1 OlBoth | 94 | +0.170 | +0.120 | 0.0331 | **只差 n_is**（結構最近閘；oos_keep/is_ratio 過）；唔准入 |
| GBPUSD H1 OlWith | 25 | −0.392 | +0.706 | 0.0346 | n_is＋e_is；唔准入 |

距目標：相對近失 ≈**9.0×**；相對 W33 仍 ≈**7.22×**。`success_claim_3y_100x=false`。

---

## 5）判定

IS-stable **0／24** → **`FAMILY_EXHAUSTED`**。唔加格／放寬／改 knobs／重開耗盡系。

---

## 6）證據

- Repo：`research/evidence/thick_edge_open_location_trend_htf_2026_12_10/`
- 跑日誌：`research/evidence/thick_edge_open_location_trend_htf_2026_12_10_run.log`
- 模組：`lib/a6research/open_location_trend_htf_{v1,strats_v1}.py`
- Runner：`lib/a6research/scripts/run_open_location_trend_htf_v1.py`
- 生成器：`lib/a6research/scripts/_gen_open_location_from_close_location.py`
- 探針：`lib/a6research/scripts/_probe_ol_freq.py`
- 分支：`cursor/open-location-trend-htf-ab20` @ `C:\workspace\a6cow`
- 全文：`docs/open-location-trend-htf-2026-12-10.md`（repo）

---

## 7）下一族

**`signed-body-trend-htf`** — `(C−O)/(H−L)` signed body（≠ |C−O| body-dominance；≠ OL／CLV／WA／PE／paused）。ENABLE=false；唔問用戶。

---

## 三句

1. **0／24；`FAMILY_EXHAUSTED`；近失≈0.0682%/日 ≪0.61%。**  
2. **success_claim=false；四→五→六位未達標；結構最近只差 n_is（XAU H1 OlBoth）。**  
3. **下一＝`signed-body-trend-htf`；ENABLE=false。**
