# 百倍所需厚邊搜尋 — trade-size-kurtosis-htf — 2026-12-10

整理時間：2026-12-11 02:46（香港時間 UTC+8）  
Tracker：**AC-313**（父 **AC-131**；上游 trade-size-skew 耗盡、報價時序＋成交等待＋條件均值規模＋大單份額族＋規模離散 CV＋規模偏度耗盡後最短下一層）  
誰做：本機工人 `bc-d390c823-96e7-5720-b11f-39fa99fefe9d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ TSS |skew|=|m3/s³|**；**≠ TSD CV=std/mean**；**≠ TS 條件均值**；**≠ LTS／SLTS／LTCS／SLTCS**；**≠ TD 成交等待**；**≠ QD／QAR／TQR／QRI**；**≠ ITS／ICX／IAS／PTIS／TID**；**≠ Kyle／RHL／DR／QS／PIN／ES−RS／Amihud／GH／MRR／HS／Gibbs／EDGE／ET／PS／FHT／AR／CS／Roll／VPIN／OFI／absorption／VDE／paused／假槓桿**；**≠ HIGHER_MOMENT_JUMP**（回報矩 ≠ 成交規模峰度）。  
※ 族名鎖定 **`trade-size-kurtosis-htf`** — 成交規模峰度：TSK=excess kurtosis(V｜event)=m4/s⁴−3；高潮／淡化用 relu(g2)；→ TskFade／With／Both。  
期望≠保證。

上游：trade-size-skew-htf FAMILY_EXHAUSTED（0／24；抬升 0；有淡化但 n_is≪100）；報價時序族 QRI→TQR→QAR→QD ＋成交等待 TD ＋條件均值 TS ＋大單份額族 LTS／SLTS／LTCS／SLTCS ＋規模離散 TSD ＋規模偏度 TSS 耗盡 → 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `trade-size-kurtosis-htf`（TSK：TSK_WIN=24；VOL_FLOOR=1.0；g2=m4/s⁴−3 of V｜event；relu 後 ≥CLIMAX_MULT·mean 淡化 → TskFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`trade-arrival-intensity-htf`（成交事件到達率 sum(trade_flag)/W；≠ TSK 峰度；≠ TSS |skew|；≠ TSD CV；≠ TS 均值；≠ LTS／SLTS／LTCS／SLTCS；≠ TD；≠ QD／QAR／TQR／QRI；≠ 衝擊份額幾何；≠ Kyle／RHL／DR／QS／PIN／ES−RS／Amihud／VPIN／OFI）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／iso／高階矩回報／MEANREV_STAT／衝擊份額幾何／報價時序／成交等待／成交規模均值／大單份額族／規模離散 CV／規模偏度）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×21；`e_is_nonpos`×20；`e_oos_nonpos`×17；`is_ratio`×5；`oos_keep`×2；`e_is_knife`×1。

近失：XAUUSD H4 TskFade／Both（n_is=42；e_is≈+0.30；e_oos≈+0.16；僅卡 n_is）。XAGUSD H1 三模 n_is=124≥100，但 e_is／e_oos≤0 或 knife／decay。診斷（凍結 knob、唔改閘）：相對 TSS，本層高潮／淡化鏈充裕（EUR H1 climaxes≈1380／fade_fires≈602；GBP H1≈1278／625；XAG H1≈1600／712），樣本牆已鬆；失敗主因係邊非正／衰減，唔係淡化稀有。幾何斷言：均勻量 → g2≈0；交錯薄／厚 → g2 負（platykurtic）；偶發極端厚 → g2 高正（leptokurtic）；路徑 ≠ TSS｜TSD｜TS｜LTS。**唔**改閘／knob 湊過閘。

讀法：機制＝「成交事件 bar 條件規模超額峰度 excess kurtosis」高潮後淡化；≠ TSS |skew|（右偏 ≠ 厚尾）；≠ TSD CV；≠ TS 條件 mean(V｜事件)；≠ LTS／SLTS／LTCS／SLTCS 門檻份額；≠ TD 成交事件間等待；≠ QD mid 修訂間等待；≠ QAR／TQR／QRI；≠ ITS／ICX／IAS／PTIS／TID；≠ Kyle λ；≠ RHL；≠ DR；≠ QS；≠ OFI／Amihud／VPIN；≠ HIGHER_MOMENT_JUMP 回報偏度／峰度。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。報價時序＋成交等待＋條件均值規模＋大單份額族＋規模離散 CV＋規模偏度已耗盡；成交規模峰度層（TSK／excess kurtosis）亦 0／24。規模矩族（mean／CV／skew／kurtosis）至此耗盡。下一最短非同構機制層＝**`trade-arrival-intensity-htf`**（成交事件到達率）。

---

## 3）證據

- `research/evidence/thick_edge_trade_size_kurtosis_htf_2026_12_10/`
- `lib/a6research/trade_size_kurtosis_htf_v1.py`／`trade_size_kurtosis_htf_strats_v1.py`
- 分支：`cursor/trade-size-kurtosis-htf-fe9d`
- PR：https://github.com/a6cow1631/a6cow/pull/231
- 手交 ts_hk：`2026-12-11 02:45:47`
