# 百倍所需厚邊搜尋 — quote-slope-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 05:45（香港時間 UTC+8）  
Tracker：**AC-358**（父 **AC-131**；上游 ES−RS×{r,|r|} 格陣耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ ESRSARC／ESRSRC**；**≠ MRARC／MRRC**；**≠ HSARC／HSRC**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ QS climax（λ 水平）**；**≠ Amihud |r|/V**；**≠ paused／假槓桿**。ES−RS×{r,|r|} 格已耗盡。  
※ 族名鎖定 **`quote-slope-return-crosscorr-htf`** — 深度代理報價斜率 λ＝((H−L)/mid)/log1p(V)（QS_WIN=24；QS_LAG=0）與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → QsrcFade／With／Both。  
期望≠保證。

上游：espread-rspread-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；ES−RS×{r,|r|} 完）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `quote-slope-return-crosscorr-htf`（QSRC：QSRC_WIN=24；QS_WIN=24；QS_LAG=0；lag-1 centered cross-corr of QS λ × signed mid r；|ρ|≥CLIMAX_MULT·mean 後淡化 → QsrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`quote-slope-abs-return-crosscorr-htf`（QS λ×|r|；≠ QSRC；≠ QS climax；≠ ESRSARC／ESRSRC；≠ Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×{r,|r|}／MRR×{r,|r|}／ES−RS×{r,|r|}／假槓桿；≠ ESRSARC／ESRSRC／MRARC／MRRC／HSARC／HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／QS climax／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`e_oos_nonpos`×18；`e_is_nonpos`×16；`n_is`×12；`oos_keep`×7；`e_is_knife`×6；`is_ratio`×6。

近失：XAU／XAG H1 **已過 n_is≥100**（132／129）；XAU With e_is≈+0.014 刀鋒＋OOS 非正。

診斷（凍結 knob、唔改閘）：
- **機制有真實 QS λ×r 互相關＋淡化**（geom 過閘；≠ ESRSRC／ESRSARC／MRRC；≠ QS climax；≠ Amihud）。
- 多 H1 格過樣本閘，敗喺邊／刀鋒／OOS。**唔**改閘／knob。

讀法：機制＝深度代理報價斜率（相對振幅／對數量）與滯後有號 mid 回報互相關；≠ QS λ 水平高潮、≠ ES−RS、≠ Amihud |r|/V。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。QS λ×r 有結構且多格過樣本閘，但邊／刀鋒／OOS 牆。下一最短非同構＝**`quote-slope-abs-return-crosscorr-htf`**（QS λ×|r|）。

---

## 3）證據

- `research/evidence/thick_edge_quote_slope_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/quote_slope_return_crosscorr_htf_v1.py`／`quote_slope_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/quote-slope-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/277 （stack on #276）
- 手交 ts_hk：`2026-12-11 05:45:14`
