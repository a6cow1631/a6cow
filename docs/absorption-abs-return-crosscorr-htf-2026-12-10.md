# 百倍所需厚邊搜尋 — absorption-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 04:30（香港時間 UTC+8）  
Tracker：**AC-345**（父 **AC-131**；上游 absorption-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ ABRC α×r**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ absorption climax（二元 effort∧compress 閘）**；**≠ Amihud／Roll**；**≠ paused／假槓桿**。  
※ 族名鎖定 **`absorption-abs-return-crosscorr-htf`** — 連續吸收分數 α=(|s|/mean_|s|)/max(rng/mean_rng,ε)（ABSORB_LOOK=24）與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → AbarcFade／With／Both。  
期望≠保證。

上游：absorption-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；α×r 有淡化但 n_is／邊牆）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `absorption-abs-return-crosscorr-htf`（ABARC：ABARC_WIN=24；ABSORB_LOOK=24；lag-1 centered cross-corr of continuous absorption α × |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → AbarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`pin-return-crosscorr-htf`（PIN／EKOP×r；≠ ABARC／ABRC／absorption climax；≠ VPINARC／VPINRC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／假槓桿；≠ ABRC α×r；≠ VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／absorption climax／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×17；`e_oos_nonpos`×15；`is_ratio`×6；`oos_keep`×5。

近失：XAU H4 AbarcWith（n_is=29；e_is≈+0.115；e_oos≈+0.081；oos_keep≈0.70；僅 n_is 牆）。最佳 n_is≈87（XAG H1；邊非正）。

診斷（凍結 knob、唔改閘）：
- **機制有真實 α×|r| 互相關＋淡化**（geom 過閘；≠ ABRC／OFIARC／VPINARC／KLARC；≠ absorption 二元 climax；≠ Amihud）。
- 失敗主因＝n_is≪100（最佳≈87）＋邊／is_ratio。**唔**改閘／knob。VPIN×{r,|r|}＋absorb×{r,|r|} 格完。

讀法：機制＝連續努力／壓縮吸收分數與滯後絕對 mid 回報互相關；≠ ABRC 有號 r、≠ absorption 二元同 bar 閘、≠ VPIN 桶毒性。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。α×|r| 有結構但樣本／邊牆。α×{r,|r|} 吸收格陣完。下一最短非同構＝**`pin-return-crosscorr-htf`**（PIN／EKOP×r）。

---

## 3）證據

- `research/evidence/thick_edge_absorption_abs_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/absorption_abs_return_crosscorr_htf_v1.py`／`absorption_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/absorption-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/264（stack on #263）
- 手交 ts_hk：`2026-12-11 04:30:00`
