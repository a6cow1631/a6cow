# 百倍所需厚邊搜尋 — kyle-lambda-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 04:16（香港時間 UTC+8）  
Tracker：**AC-341**（父 **AC-131**；上游 ofi-abs-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ KLRC λ×r**；**≠ OFIRC／OFIARC**；**≠ QRSRC／ESRC／RSRC**；**≠ Kyle intensity climax**；**≠ Amihud／Roll**；**≠ paused／假槓桿**。OFI×{r,|r|} 格已耗盡。  
※ 族名鎖定 **`kyle-lambda-abs-return-crosscorr-htf`** — Kyle λ=|ΔP|/|Σs|（IMPACT_WIN=4）與 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → KlarcFade／With／Both。  
期望≠保證。

上游：ofi-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；OFI×|r| 有淡化但 n_is／邊牆；OFI×{r,|r|} 格完）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `kyle-lambda-abs-return-crosscorr-htf`（KLARC：KLARC_WIN=24；IMPACT_WIN=4；lag-1 centered cross-corr of λ=|ΔP|/|Σs| × |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → KlarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`vpin-return-crosscorr-htf`（VPIN×r；≠ KLARC／KLRC／OFIARC／OFIRC；≠ VPIN climax）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／OFI×{r,|r|}／Kyle λ×r 同構格／假槓桿；≠ KLRC／OFIRC／OFIARC／QRSRC／ESRC／RSRC／Kyle intensity／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_oos_nonpos`×18；`e_is_nonpos`×16；`oos_keep`×5；`is_ratio`×5。

近失：XAG H1 KlarcWith（n_is=56；e_is≈+0.224；e_oos≈+0.206 — 僅樣本牆）。最佳 n_is≈66（EUR H1；邊非正）。

診斷（凍結 knob、唔改閘）：
- **機制有真實 λ×|r| 互相關＋淡化**（geom 過閘；≠ KLRC 有號 r；≠ OFIARC；≠ Kyle intensity／Amihud）。
- 失敗主因＝n_is≪100（最佳≈66）＋邊／oos_keep。**唔**改閘／knob。Kyle λ×{r,|r|}＋OFI×{r,|r|}＋價差×r 格完。

讀法：機制＝衝擊價差／有號量（Kyle λ）與滯後絕對 mid 回報互相關；≠ KLRC 有號 r、≠ OFI 族。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。Kyle λ×|r| 有結構但樣本／邊牆。下一最短非同構＝**`vpin-return-crosscorr-htf`**（VPIN×r）。

---

## 3）證據

- `research/evidence/thick_edge_kyle_lambda_abs_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/kyle_lambda_abs_return_crosscorr_htf_v1.py`／`kyle_lambda_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/kyle-lambda-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/260（stack on #259）
- 手交 ts_hk：`2026-12-11 04:16:00`
