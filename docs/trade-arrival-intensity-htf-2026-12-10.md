# 百倍所需厚邊搜尋 — trade-arrival-intensity-htf — 2026-12-10

整理時間：2026-12-11 02:49（香港時間 UTC+8）  
Tracker：**AC-314**（父 **AC-131**；上游 trade-size-kurtosis 耗盡、報價時序＋成交等待＋條件均值規模＋大單份額族＋規模矩族 mean／CV／skew／kurtosis 耗盡後最短下一層）  
誰做：本機工人 `bc-5e05b04f-b08a-54ea-b6bd-d7199fb49d3a` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ TSK excess kurtosis**；**≠ TSS |skew|**；**≠ TSD CV**；**≠ TS 條件均值**；**≠ LTS／SLTS／LTCS／SLTCS**；**≠ TD 成交等待**；**≠ QD／QAR／TQR／QRI**；**≠ ITS／ICX／IAS／PTIS／TID**；**≠ Kyle／RHL／DR／QS／PIN／ES−RS／Amihud／GH／MRR／HS／Gibbs／EDGE／ET／PS／FHT／AR／CS／Roll／VPIN／OFI／absorption／VDE／paused／假槓桿**；**≠ HIGHER_MOMENT_JUMP**。  
※ 族名鎖定 **`trade-arrival-intensity-htf`** — 成交事件到達率：TAI=sum(trade_flag)/W；高潮後淡化 → TaiFade／With／Both。  
期望≠保證。

上游：trade-size-kurtosis-htf FAMILY_EXHAUSTED（0／24；抬升 0）；規模矩族（mean／CV／skew／kurtosis）耗盡 → 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `trade-arrival-intensity-htf`（TAI：TAI_WIN=24；VOL_FLOOR=1.0；sum(trade_flag)/W；≥CLIMAX_MULT·mean 後淡化 → TaiFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`volume-arrival-intensity-htf`（成交量吞吐率 sum(V)/W；≠ TAI 計數到達率；≠ TSK／TSS／TSD／TS 規模矩；≠ LTS／SLTS／LTCS／SLTCS；≠ TD；≠ QD／QAR／TQR／QRI；≠ 衝擊份額幾何；≠ Kyle／RHL／DR／QS／PIN／ES−RS／Amihud／VPIN／OFI）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／iso／高階矩回報／MEANREV_STAT／衝擊份額幾何／報價時序／成交等待／規模矩族／大單份額族）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×24；`e_oos_nonpos`×24。

近失：無（24／24 皆 n_is=0；e_is=e_oos=0）。診斷（凍結 knob、唔改閘）：HTF 上 tick_volume≥VOL_FLOOR=1 幾乎每 bar 成立 → TAI≈1.0（計數／W≈W／W）；到達率高潮（≥2×mean）極稀（EUR／GBP／XAU／XAG H1 各約 12 次）且 6 bar 內唔回落至 0.45×高潮 → 淡化鏈樣本牆（fade_fires=0）。同構於 QAR 在 mid 飽和時嘅失敗模式，但機制係成交事件計數 ≠ 報價修訂計數（幾何斷言已證稀疏成交＋忙碌 mid → TAI 低、QAR≈1）。**唔**改閘／knob 湊過閘。

讀法：機制＝「純成交事件計數到達率」高潮後淡化；≠ QAR mid 修訂計數到達率；≠ TD 成交事件間等待（雙偶）；≠ TSK／TSS／TSD／TS 規模矩；≠ LTS／SLTS／LTCS／SLTCS 門檻份額；≠ QD／TQR／QRI；≠ ITS／ICX／IAS／PTIS／TID；≠ Kyle λ；≠ RHL；≠ DR；≠ QS；≠ OFI／Amihud／VPIN；≠ HIGHER_MOMENT_JUMP。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。報價時序＋成交等待＋條件均值規模＋大單份額族＋規模矩族已耗盡；成交事件計數到達率層（TAI）亦 0／24（HTF 量事件飽和）。下一最短非同構機制層＝**`volume-arrival-intensity-htf`**（成交量吞吐率 sum(V)/W）。

---

## 3）證據

- `research/evidence/thick_edge_trade_arrival_intensity_htf_2026_12_10/`
- `lib/a6research/trade_arrival_intensity_htf_v1.py`／`trade_arrival_intensity_htf_strats_v1.py`
- 分支：`cursor/trade-arrival-intensity-htf-9d3a`
- PR：https://github.com/a6cow1631/a6cow/pull/232
- 手交 ts_hk：`2026-12-11 02:48:45`
