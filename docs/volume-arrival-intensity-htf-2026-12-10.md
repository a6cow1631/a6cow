# 百倍所需厚邊搜尋 — volume-arrival-intensity-htf — 2026-12-10

整理時間：2026-12-11 02:55（香港時間 UTC+8）  
Tracker：**AC-315**（父 **AC-131**；上游 trade-arrival-intensity 耗盡、報價時序＋成交等待＋條件均值規模＋大單份額族＋規模矩族＋成交筆數到達率耗盡後最短下一層）  
誰做：本機工人 `bc-1e12fe7e-70d4-5d5f-9bab-706adc3af951` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ TAI sum(trade_flag)/W**；**≠ TSK excess kurtosis**；**≠ TSS |skew|**；**≠ TSD CV**；**≠ TS 條件均值**；**≠ LTS／SLTS／LTCS／SLTCS**；**≠ TD 成交等待**；**≠ QD／QAR／TQR／QRI**；**≠ RVOL thrust**；**≠ ITS／ICX／IAS／PTIS／TID**；**≠ Kyle／RHL／DR／QS／PIN／ES−RS／Amihud／GH／MRR／HS／Gibbs／EDGE／ET／PS／FHT／AR／CS／Roll／VPIN／OFI／absorption／VDE／paused／假槓桿**；**≠ HIGHER_MOMENT_JUMP**。  
※ 族名鎖定 **`volume-arrival-intensity-htf`** — 成交量吞吐到達率：VAI=sum(V)/W；高潮後淡化 → VaiFade／With／Both。  
期望≠保證。

上游：trade-arrival-intensity-htf FAMILY_EXHAUSTED（0／24；抬升 0；HTF tick_volume 飽和 → TAI≈1.0／fade_fires=0）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `volume-arrival-intensity-htf`（VAI：VAI_WIN=24；VOL_FLOOR=1.0；sum(V)/W；≥CLIMAX_MULT·mean 後淡化 → VaiFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`signed-volume-arrival-intensity-htf`（簽署量吞吐率 sum(s)/W；≠ VAI 未簽署吞吐；≠ TAI 計數到達率；≠ TSK／TSS／TSD／TS 規模矩；≠ LTS／SLTS／LTCS／SLTCS；≠ TD；≠ QD／QAR／TQR／QRI；≠ RVOL；≠ 衝擊份額幾何；≠ Kyle／RHL／DR／QS／PIN／ES−RS／Amihud／VPIN／OFI）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／iso／高階矩回報／MEANREV_STAT／衝擊份額幾何／報價時序／成交等待／規模矩族／大單份額族／成交筆數到達率）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×24；`e_oos_nonpos`×24。

近失：無（24／24 皆 n_is=0；e_is=e_oos=0）。診斷（凍結 knob、唔改閘）：VAI 有真實量級變異（EUR H1 mean≈2020、cv≈0.35；XAU H1 mean≈15747、cv≈0.61；≠ TAI 飽和≈1.0），高潮稀有（H1≈11–14；H4≈5–6）但 6／3 bar 內唔回落至 0.45×高潮 → 淡化鏈樣本牆（fade_fires=0）。機制已脫離「筆數飽和」，但仍困於「吞吐高潮後慢消退」。**唔**改閘／knob 湊過閘。

讀法：機制＝「純成交量吞吐到達率」高潮後淡化；≠ TAI 純成交事件計數到達率；≠ RVOL 單 bar／先驗均值相對量；≠ TS 條件 mean(V｜event)；≠ TSK／TSS／TSD；≠ LTS／SLTS／LTCS／SLTCS；≠ TD；≠ QD／QAR／TQR／QRI；≠ ITS／ICX／IAS／PTIS／TID；≠ Kyle λ；≠ RHL；≠ DR；≠ QS；≠ OFI／Amihud／VPIN；≠ HIGHER_MOMENT_JUMP。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。報價時序＋成交等待＋條件均值規模＋大單份額族＋規模矩族＋成交筆數到達率已耗盡；成交量吞吐到達率層（VAI）亦 0／24（高潮稀／fade_fires=0）。下一最短非同構機制層＝**`signed-volume-arrival-intensity-htf`**（簽署量吞吐率 sum(s)/W）。

---

## 3）證據

- `research/evidence/thick_edge_volume_arrival_intensity_htf_2026_12_10/`
- `lib/a6research/volume_arrival_intensity_htf_v1.py`／`volume_arrival_intensity_htf_strats_v1.py`
- 分支：`cursor/volume-arrival-intensity-htf-f951`
- PR：https://github.com/a6cow1631/a6cow/pull/233
- 手交 ts_hk：`2026-12-11 02:53:37`
