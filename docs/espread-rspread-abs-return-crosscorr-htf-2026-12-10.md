# 百倍所需厚邊搜尋 — espread-rspread-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 05:42（香港時間 UTC+8）  
Tracker：**AC-357**（父 **AC-131**；上游 espread-rspread-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ ESRSRC（(ES−RS)×r）**；**≠ MRARC／MRRC**；**≠ HSARC／HSRC**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ 單獨 ESRC／RSRC**；**≠ ES−RS climax**；**≠ paused／假槓桿**。ESRSRC 已耗盡。  
※ 族名鎖定 **`espread-rspread-abs-return-crosscorr-htf`** — |ES−RS| 知情選擇強度（ER_WIN=24；ER_TAU=1）與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → EsrsarcFade／With／Both。  
期望≠保證。

上游：espread-rspread-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；ES−RS×r 完）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `espread-rspread-abs-return-crosscorr-htf`（ESRSARC：ESRSARC_WIN=24；ER_WIN=24；ER_TAU=1；lag-1 centered cross-corr of |ES−RS| × |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → EsrsarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ ES−RS×{r,|r|} 格陣完。下一＝`quote-slope-return-crosscorr-htf`（報價斜率×r；≠ ESRSARC／ESRSRC；≠ ESRC／RSRC；≠ ES−RS climax；≠ MRARC／MRRC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×{r,|r|}／MRR×{r,|r|}／ES−RS×r／單獨 ES／RS／假槓桿；≠ ESRSRC／MRARC／MRRC／HSARC／HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／ESRC／RSRC／ES−RS climax／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_oos_nonpos`×20；`e_is_nonpos`×12；`oos_keep`×12；`is_ratio`×2。

近失：EUR／GBP H1（n_is≈79／78；樣本牆；GBP Fade／Both e_is≈+0.041 但 e_oos 非正）。**無格過 n_is≥100**。

診斷（凍結 knob、唔改閘）：
- **機制有真實 |ES−RS|×|r| 互相關＋淡化**（geom 過閘；≠ ESRSRC／MRARC／ESRC／RSRC；≠ ES−RS climax；≠ Amihud）。
- **全格 n_is 牆**。**唔**改閘／knob。ES−RS×{r,|r|} 格陣完。

讀法：機制＝有效−實現價差知情選擇強度與滯後絕對 mid 回報互相關；≠ ESRSRC 有號 r、≠ 單獨 ES／RS×r、≠ ES−RS 強度水平高潮。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。(ES−RS)×|r| 有結構但樣本／邊牆。ES−RS×{r,|r|} 格陣完。下一最短非同構＝**`quote-slope-return-crosscorr-htf`**（深度代理報價斜率×r）。

---

## 3）證據

- `research/evidence/thick_edge_espread_rspread_abs_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/espread_rspread_abs_return_crosscorr_htf_v1.py`／`espread_rspread_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/espread-rspread-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/276 （stack on #275）
- 手交 ts_hk：`2026-12-11 05:42:07`
