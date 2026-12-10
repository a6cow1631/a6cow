# 百倍所需厚邊搜尋 — trade-size-htf — 2026-12-10

整理時間：2026-12-11 02:18（香港時間 UTC+8）  
Tracker：**AC-306**（父 **AC-131**；上游 trade-duration 耗盡、報價時序＋成交等待層耗盡後最短下一層）  
誰做：本機工人 `bc-4fea6fb9-5bed-5794-8154-c28aed16d874` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ TD 成交等待**；**≠ QD 修訂間等待**；**≠ QAR 計數到達率**；**≠ TQR 成交／修訂混比**；**≠ QRI |Δmid|/mid 強度**；**≠ ITS 短／長 π 差**；**≠ ICX π-對-規模曲率**；**≠ IAS 買賣不對稱**；**≠ PTIS 單視界水平份額**；**≠ TID 臨時 mid HL**；**≠ Kyle 線性 λ**；**≠ RHL HL-range 恢復**；**≠ DR 量回補 HL**；**≠ quote-slope 水平 λ**；**≠ PIN／ES−RS／Amihud／GH／MRR／HS／Gibbs／EDGE／ET／PS／FHT／AR／CS／Roll／VPIN／OFI／absorption／VDE／paused／假槓桿**。  
※ 族名鎖定 **`trade-size-htf`** — 條件成交規模：TS=mean(V｜成交事件 bar)；高潮後淡化 → TsFade／With／Both。  
期望≠保證。

上游：trade-duration-htf FAMILY_EXHAUSTED（0／24；抬升 0）；報價時序族 QRI→TQR→QAR→QD ＋成交等待 TD 耗盡 → 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `trade-size-htf`（TS：TS_WIN=24；VOL_FLOOR=1.0；mean(V｜V≥floor 事件 bar)；≥CLIMAX_MULT·mean 後淡化 → TsFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`large-trade-share-htf`（大單份額＝sum(V｜V≥k·滾動 mean size)/sum(V)；≠ TS 條件均值；≠ TD 等待；≠ QD／QAR／TQR／QRI；≠ ITS／ICX／IAS／PTIS／TID／Kyle／RHL／DR／QS；≠ PIN／ES−RS／Amihud／VPIN／OFI）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／iso／高階矩／MEANREV_STAT／衝擊份額幾何／報價時序／成交等待）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×24；`e_oos_nonpos`×24。

近失：無（24／24 皆 n_is=0；e_is=e_oos=0）。診斷（凍結 knob、唔改閘）：HTF 上條件 mean(V｜事件) 平滑 → p95 ratio≈1.21–1.29（遠低於 CLIMAX_MULT=2）；稀有邊界高潮（EUR／XAU／XAG／GBP H1 climaxes≈11–14、H4≈5；max_ratio 常＝WIN=24 單點偽高潮）且 FADE_MAX 內唔回落至 0.45×高潮 → fade_fires=0 → 淡化鏈樣本牆。**唔**改閘／knob 湊過閘。

讀法：機制＝「成交事件 bar 條件平均規模」大單高潮後淡化；≠ TD 成交事件間等待（幾何斷言：解耦合成路徑不同構）；≠ QD mid 修訂間等待；≠ QAR sum(rev_flag)/W 計數到達率；≠ TQR sum(V)/n_rev 成交／修訂混比；≠ QRI 條件 mean(|Δmid|/mid｜流量閘) 尺寸強度；≠ ITS／ICX／IAS／PTIS／TID；≠ Kyle λ；≠ RHL；≠ DR；≠ QS；≠ OFI／Amihud／VPIN。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。報價時序＋成交等待已耗盡；成交規模均值層（TS）亦 0／24。下一最短非同構機制層＝**`large-trade-share-htf`**。

---

## 3）證據

- `research/evidence/thick_edge_trade_size_htf_2026_12_10/`
- `lib/a6research/trade_size_htf_v1.py`／`trade_size_htf_strats_v1.py`
- 分支：`cursor/trade-size-htf-d874`
- PR：https://github.com/a6cow1631/a6cow/pull/222
- 手交 ts_hk：`2026-12-11 02:17:23`
