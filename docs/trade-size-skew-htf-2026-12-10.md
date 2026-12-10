# 百倍所需厚邊搜尋 — trade-size-skew-htf — 2026-12-10

整理時間：2026-12-11 02:45（香港時間 UTC+8）  
Tracker：**AC-312**（父 **AC-131**；上游 trade-size-dispersion 耗盡、報價時序＋成交等待＋條件均值規模＋大單份額族＋規模離散 CV 耗盡後最短下一層）  
誰做：本機工人 `bc-6e8e6275-ca3c-5014-af05-b71c00f3c970` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ TSD CV=std/mean**；**≠ TS 條件均值**；**≠ LTS／SLTS／LTCS／SLTCS**；**≠ TD 成交等待**；**≠ QD／QAR／TQR／QRI**；**≠ ITS／ICX／IAS／PTIS／TID**；**≠ Kyle／RHL／DR／QS／PIN／ES−RS／Amihud／GH／MRR／HS／Gibbs／EDGE／ET／PS／FHT／AR／CS／Roll／VPIN／OFI／absorption／VDE／paused／假槓桿**；**≠ HIGHER_MOMENT_JUMP**（回報矩 ≠ 成交規模偏度）。  
※ 族名鎖定 **`trade-size-skew-htf`** — 成交規模偏度：TSS=|skew(V｜event)|=|m3/s³|；高潮後淡化 → TssFade／With／Both。  
期望≠保證。

上游：trade-size-dispersion-htf FAMILY_EXHAUSTED（0／24；抬升 0；CV 高潮稀有／fade_fires=0）；報價時序族 QRI→TQR→QAR→QD ＋成交等待 TD ＋條件均值 TS ＋大單份額族 LTS／SLTS／LTCS／SLTCS ＋規模離散 TSD 耗盡 → 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `trade-size-skew-htf`（TSS：TSS_WIN=24；VOL_FLOOR=1.0；|g1|=|m3/s³| of V｜event；≥CLIMAX_MULT·mean 後淡化 → TssFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`trade-size-kurtosis-htf`（excess kurtosis(V｜event)；≠ TSS |skew|；≠ TSD CV；≠ TS 均值；≠ LTS／SLTS／LTCS／SLTCS；≠ TD；≠ QD／QAR／TQR／QRI；≠ 衝擊份額幾何；≠ Kyle／RHL／DR／QS／PIN／ES−RS／Amihud／VPIN／OFI）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／iso／高階矩回報／MEANREV_STAT／衝擊份額幾何／報價時序／成交等待／成交規模均值／大單份額族／規模離散 CV）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×20；`e_oos_nonpos`×22；`oos_keep`×4；`is_ratio`×2。

近失：無（最大 n_is≈21≪100；多數 e_is／e_oos≤0）。診斷（凍結 knob、唔改閘）：相對 TSD，本層確有非零淡化鏈（EUR H1 climaxes≈657／fade_fires≈46；GBP H1≈797／94；XAG H1≈464／57），但一日一單＋FADE 窗仍遠未達 n_is≥100 → 樣本牆。幾何斷言：均勻量 → |skew|≈0；交錯薄／厚 → |skew|≈0 但 CV 高；右偏（多數薄＋偶發厚）→ |skew| 高。**唔**改閘／knob 湊過閘。

讀法：機制＝「成交事件 bar 條件規模絕對偏度 |skew|」高潮後淡化；≠ TSD CV（對稱兩點分佈 → CV 高、|skew|≈0）；≠ TS 條件 mean(V｜事件)；≠ LTS／SLTS／LTCS／SLTCS 門檻份額；≠ TD 成交事件間等待；≠ QD mid 修訂間等待；≠ QAR／TQR／QRI；≠ ITS／ICX／IAS／PTIS／TID；≠ Kyle λ；≠ RHL；≠ DR；≠ QS；≠ OFI／Amihud／VPIN；≠ HIGHER_MOMENT_JUMP 回報偏度／峰度。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。報價時序＋成交等待＋條件均值規模＋大單份額族＋規模離散 CV 已耗盡；成交規模偏度層（TSS／|skew|）亦 0／24。下一最短非同構機制層＝**`trade-size-kurtosis-htf`**（成交規模峰度）。

---

## 3）證據

- `research/evidence/thick_edge_trade_size_skew_htf_2026_12_10/`
- `lib/a6research/trade_size_skew_htf_v1.py`／`trade_size_skew_htf_strats_v1.py`
- 分支：`cursor/trade-size-skew-htf-c970`
- PR：https://github.com/a6cow1631/a6cow/pull/230
- 手交 ts_hk：`2026-12-11 02:42:30`
