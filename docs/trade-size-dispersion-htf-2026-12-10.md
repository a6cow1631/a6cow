# 百倍所需厚邊搜尋 — trade-size-dispersion-htf — 2026-12-10

整理時間：2026-12-11 02:40（香港時間 UTC+8）  
Tracker：**AC-311**（父 **AC-131**；上游 signed-large-trade-count-share 耗盡、報價時序＋成交等待＋條件均值規模＋大單份額族 LTS／SLTS／LTCS／SLTCS 耗盡後最短下一層）  
誰做：本機工人 `bc-0ac43c22-4835-51ea-8bc1-6bc2f9942863` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ SLTCS 簽署計數淨份額**；**≠ LTCS 未簽署計數份額**；**≠ SLTS 簽署量淨份額**；**≠ LTS 未簽署量總份額**；**≠ TS 條件均值**；**≠ TD 成交等待**；**≠ QD／QAR／TQR／QRI**；**≠ ITS／ICX／IAS／PTIS／TID**；**≠ Kyle／RHL／DR／QS／PIN／ES−RS／Amihud／GH／MRR／HS／Gibbs／EDGE／ET／PS／FHT／AR／CS／Roll／VPIN／OFI／absorption／VDE／paused／假槓桿**。  
※ 族名鎖定 **`trade-size-dispersion-htf`** — 成交規模離散：TSD=CV=std(V｜event)/mean(V｜event)；高潮後淡化 → TsdFade／With／Both。  
期望≠保證。

上游：signed-large-trade-count-share-htf FAMILY_EXHAUSTED（0／24；抬升 0）；報價時序族 QRI→TQR→QAR→QD ＋成交等待 TD ＋條件均值 TS ＋大單份額族 LTS／SLTS／LTCS／SLTCS 耗盡 → 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `trade-size-dispersion-htf`（TSD：TSD_WIN=24；VOL_FLOOR=1.0；CV=std(V｜event)/mean(V｜event)；≥CLIMAX_MULT·mean 後淡化 → TsdFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`trade-size-skew-htf`（skew(V｜event)；≠ TSD CV；≠ TS 均值；≠ LTS／SLTS／LTCS／SLTCS；≠ TD；≠ QD／QAR／TQR／QRI；≠ 衝擊份額幾何；≠ Kyle／RHL／DR／QS／PIN／ES−RS／Amihud／VPIN／OFI）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／iso／高階矩／MEANREV_STAT／衝擊份額幾何／報價時序／成交等待／成交規模均值／大單份額族）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×24；`e_oos_nonpos`×24。

近失：無（24／24 皆 n_is=0；e_is=e_oos=0）。診斷（凍結 knob、唔改閘）：HTF 上 CV 均值≈0.44–0.58；p95 ratio≈1.14–1.33（遠低於 CLIMAX_MULT=2）；稀有邊界高潮（EUR／XAU H1 climaxes≈44–46、XAG／GBP H1≈23–31、H4≈6；max_ratio 常＝WIN=24 單點偽高潮）且 FADE_MAX 內唔回落至 0.45×高潮 → fade_fires=0 → 淡化鏈樣本牆。**唔**改閘／knob 湊過閘。

讀法：機制＝「成交事件 bar 條件規模離散（CV）」高潮後淡化；≠ TS 條件 mean(V｜事件)（幾何斷言：均勻大單 → TS 高、CV≈0；交錯薄／厚 → CV 高、TS 可中等）；≠ LTS／SLTS／LTCS／SLTCS 門檻份額；≠ TD 成交事件間等待；≠ QD mid 修訂間等待；≠ QAR／TQR／QRI；≠ ITS／ICX／IAS／PTIS／TID；≠ Kyle λ；≠ RHL；≠ DR；≠ QS；≠ OFI／Amihud／VPIN。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。報價時序＋成交等待＋條件均值規模＋大單份額族已耗盡；成交規模離散層（TSD／CV）亦 0／24。下一最短非同構機制層＝**`trade-size-skew-htf`**（成交規模偏度）。

---

## 3）證據

- `research/evidence/thick_edge_trade_size_dispersion_htf_2026_12_10/`
- `lib/a6research/trade_size_dispersion_htf_v1.py`／`trade_size_dispersion_htf_strats_v1.py`
- 分支：`cursor/trade-size-dispersion-htf-2863`
- PR：https://github.com/a6cow1631/a6cow/pull/229
- 手交 ts_hk：`2026-12-11 02:39:23`
