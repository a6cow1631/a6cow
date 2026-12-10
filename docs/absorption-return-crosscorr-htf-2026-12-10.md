# 百倍所需厚邊搜尋 — absorption-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 04:23（香港時間 UTC+8）  
Tracker：**AC-344**（父 **AC-131**；上游 vpin-abs-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ absorption climax（二元 effort∧compress 閘）**；**≠ Amihud／Roll**；**≠ paused／假槓桿**。VPIN×{r,|r|} 格已耗盡。  
※ 族名鎖定 **`absorption-return-crosscorr-htf`** — 連續吸收分數 α=(|s|/mean_|s|)/max(rng/mean_rng,ε)（ABSORB_LOOK=24）與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → AbrcFade／With／Both。  
期望≠保證。

上游：vpin-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；τ×|r| 有淡化但 n_is／邊牆；VPIN×{r,|r|} 格完）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `absorption-return-crosscorr-htf`（ABRC：ABRC_WIN=24；ABSORB_LOOK=24；lag-1 centered cross-corr of continuous absorption α × r；|ρ|≥CLIMAX_MULT·mean 後淡化 → AbrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`absorption-abs-return-crosscorr-htf`（α×|r|；≠ ABRC／absorption climax；≠ VPINARC／OFIRC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／假槓桿；≠ VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／absorption climax／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×20；`e_oos_nonpos`×13；`is_ratio`×11；`oos_keep`×4。

近失：XAU H1 AbrcFade（n_is=72；e_is≈+0.365；e_oos 非正／oos_keep 牆）。最佳 n_is≈83（XAG H1；邊非正）。

診斷（凍結 knob、唔改閘）：
- **機制有真實 α×r 互相關＋淡化**（geom 過閘；≠ OFIRC／VPINRC／KLRC；≠ absorption 二元 climax；≠ Amihud）。
- 失敗主因＝n_is≪100（最佳≈83）＋邊／is_ratio。**唔**改閘／knob。VPIN×{r,|r|}＋absorb×r 格完。

讀法：機制＝連續努力／壓縮吸收分數與滯後有號 mid 回報互相關；≠ absorption 二元同 bar 閘、≠ VPIN 桶毒性。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。α×r 有結構但樣本／邊牆。下一最短非同構＝**`absorption-abs-return-crosscorr-htf`**（α×|r|）。

---

## 3）證據

- `research/evidence/thick_edge_absorption_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/absorption_return_crosscorr_htf_v1.py`／`absorption_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/absorption-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/263（stack on #262）
- 手交 ts_hk：`2026-12-11 04:23:00`
