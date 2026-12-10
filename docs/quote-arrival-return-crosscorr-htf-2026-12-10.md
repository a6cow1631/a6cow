# 百倍所需厚邊搜尋 — quote-arrival-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 03:40（香港時間 UTC+8）  
Tracker：**AC-329**（父 **AC-131**；上游 trade-arrival-abs-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ TAARC／TARC λ×回報**；**≠ QAR 平均修訂強度高潮**；**≠ UVRC／TAI**；**≠ paused／假槓桿**；**禁再開其餘成交到達旗標×回報同構格**。  
※ 族名鎖定 **`quote-arrival-return-crosscorr-htf`** — mid 修訂旗標 κ=1{|Δm|/mid≥REV_FLOOR} 與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → QarcFade／With／Both。  
期望≠保證。

上游：trade-arrival-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；HTF λ≡1 飽和；成交到達旗標×回報格關閉）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `quote-arrival-return-crosscorr-htf`（QARC：QARC_WIN=24；REV_FLOOR=1e-5；lag-1 centered cross-corr of κ×signed r_lag；quote-event；|ρ|≥CLIMAX_MULT·mean 後淡化 → QarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`quote-revision-intensity-return-crosscorr-htf`（|Δmid|/mid 修訂**量級**強度×有號 r；≠ QARC κ×r；≠ QAR／QRI 平均強度高潮；≠ TARC／TAARC λ；≠ UVRC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／成交到達旗標×回報／到達強度族／假槓桿）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×20；`e_oos_nonpos`×15；`is_ratio`×7；`oos_keep`×3；`e_is_knife`×1。

近失：GBP H4 QarcWith（n_is=5；e_is≈+0.514；e_oos≈+0.268；is_ratio≈1.92；oos_keep≈0.52 — **只** n_is 牆）。

診斷（凍結 knob、唔改閘）：
- **機制有真實 κ×signed-r 互相關＋淡化**（≠ TARC λ 飽和死）：H1 climaxes≈236–1051、fade_fires≈53–220；EUR mean|ρ|≈0.054。
- vs QAR H1 corr≈−0.26–+0.07（近正交 — |ρ|≠平均到達率）；TARC ρ≡0 → corr 無定義。
- 失敗主因＝n_is≪100（H1 最佳≈42）＋邊非正／OOS。**唔**改閘／knob。

讀法：機制＝報價／mid **修訂有無**與滯後有號 mid 回報互相關；≠ QAR 平均修訂率高潮；≠ 成交到達旗標 λ；≠ UVRC 量級×r。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。報價修訂旗標×有號 r 有淡化但樣本牆。下一最短非同構＝**`quote-revision-intensity-return-crosscorr-htf`**（修訂**量級**×r；離開 0/1 旗標）。

---

## 3）證據

- `research/evidence/thick_edge_quote_arrival_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/quote_arrival_return_crosscorr_htf_v1.py`／`quote_arrival_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/quote-arrival-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/248
- 手交 ts_hk：`2026-12-11 03:38:58`
