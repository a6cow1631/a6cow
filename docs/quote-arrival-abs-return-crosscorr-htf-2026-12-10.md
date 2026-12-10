# 百倍所需厚邊搜尋 — quote-arrival-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 03:48（香港時間 UTC+8）  
Tracker：**AC-332**（父 **AC-131**；上游 quote-revision-intensity-abs-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ QRIARC ι×|r|**；**≠ QRIRC ι×r**；**≠ QARC κ×r**；**≠ QAR／QRI**；**≠ TARC／TAARC**；**≠ paused／假槓桿**。  
※ 族名鎖定 **`quote-arrival-abs-return-crosscorr-htf`** — mid 修訂到達旗標 κ 與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → QaarcFade／With／Both。  
期望≠保證。

上游：quote-revision-intensity-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；ι×{|r|,r} 格完）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `quote-arrival-abs-return-crosscorr-htf`（QAARC：QAARC_WIN=24；REV_FLOOR=1e-5；lag-1 centered cross-corr of mid-revision flag κ×|r|_lag；|ρ|≥CLIMAX_MULT·mean 後淡化 → QaarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`signed-quote-revision-return-crosscorr-htf`（δ=sign(Δmid)×r；≠ QAARC κ×|r|；≠ QARC κ×r；≠ QRIARC／QRIRC；≠ QAR／QRI；≠ TARC／TAARC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／QRIARC／QRIRC／QARC／成交到達旗標×回報／假槓桿）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_oos_nonpos`×14；`e_is_nonpos`×12；`is_ratio`×8；`oos_keep`×6。

近失：XAG H1 QaarcFade（n_is=1；e_is≈+0.892；e_oos≈+0.641；oos_keep≈0.72 — **僅** n_is；樣本極稀）。最佳 n_is≈31（EUR H1）。

診斷（凍結 knob、唔改閘）：
- **κ 於 HTF 近飽和**（H1 κ_rate≈0.980–0.998）→ mean|ρ| 弱（≈0.009–0.056）；仍有 climax／fade（FX climaxes≈928–989、fade_fires≈111–170；金屬更稀 clim≈215–291／fade≈28）。
- vs QARC corr≈−0.30–+0.40（|r|≠signed r）；vs QRIARC corr≈0.03–0.09（近正交 — flag≠size）；vs QAR corr≈−0.37–−0.11。
- 失敗主因＝n_is≪100（最佳≈31）＋邊非正／衰減。**唔**改閘／knob。κ×{|r|,r}＋ι×{|r|,r} 報價格陣完。

讀法：機制＝mid 修訂**到達旗標**與滯後絕對 mid 回報互相關；≠ QARC 有號 r；≠ QRIARC 量級；≠ QAR 平均到達率；≠ TARC／TAARC。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。κ HTF 飽和＋樣本牆。下一最短非同構＝**`signed-quote-revision-return-crosscorr-htf`**（sign(Δmid)×r）。

---

## 3）證據

- `research/evidence/thick_edge_quote_arrival_abs_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/quote_arrival_abs_return_crosscorr_htf_v1.py`／`quote_arrival_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/quote-arrival-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/251（stack on #250）
- 手交 ts_hk：`2026-12-11 03:48:00`
