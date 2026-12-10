# 百倍所需厚邊搜尋 — resilience-half-life-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 05:55（香港時間 UTC+8）  
Tracker：**AC-361**（父 **AC-131**；上游 RHL×r 格耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ RHRC**；**≠ RHL climax**；**≠ QSARC／QSRC**；**≠ Amihud**；**≠ OU HL**；**≠ ESRSARC／ESRSRC**；**≠ MRARC／MRRC**；**≠ HSARC／HSRC**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ paused／假槓桿**。RHRC 已耗盡。  
※ 族名鎖定 **`resilience-half-life-abs-return-crosscorr-htf`** — 薄簿 HL-range 恢復半衰期強度 RHL（RHL_WIN=24；H1 RHL_MAX=12／H4=6）與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → RharcFade／With／Both。  
期望≠保證。

上游：resilience-half-life-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；RHL×r 完）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `resilience-half-life-abs-return-crosscorr-htf`（RHARC：RHARC_WIN=24；RHL_WIN=24；H1 M=12／H4 M=6；lag-1 centered cross-corr of RHL × abs mid |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → RharcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。RHL×{r,|r|} 格完。※ 下一＝`depth-replenishment-return-crosscorr-htf`（量／深度回補半衰期 × r；≠ RHARC／RHRC；≠ RHL climax；≠ DR climax；≠ Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×{r,|r|}／MRR×{r,|r|}／ES−RS×{r,|r|}／QS×{r,|r|}／RHL×r／假槓桿；≠ RHRC／RHL climax／QSARC／QSRC／ESRSARC／ESRSRC／MRARC／MRRC／HSARC／HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Amihud／OU HL／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_oos_nonpos`×24；`e_is_nonpos`×20；`oos_keep`×4；`e_is_knife`×1。

近失：XAU H1 n_is=4；EUR／GBP H1 n_is=3（EUR Fade e_is≈+0.168 但 OOS=0）；多數 H4／XAG n_is=0。淡化鏈極稀 → 樣本牆。**唔**改閘／knob。

診斷（凍結 knob、唔改閘）：
- **機制有真實 RHL×|r| 互相關＋淡化**（geom 過閘；≠ RHRC；≠ RHL climax；≠ QSARC；≠ Amihud）。
- HTF 上 |ρ| 高潮→淡化極稀（同 RHRC／RHL climax n_is 牆）。**唔**改閘／knob。

讀法：機制＝薄簿 HL-range 恢復半衰期與滯後絕對 mid 回報互相關；≠ RHL×r、≠ RHL 強度水平高潮、≠ QS λ、≠ Amihud |r|/V、≠ OU 價格半衰期。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。RHL×|r| 有結構但樣本牆。RHL×{r,|r|} 格陣完。下一最短非同構＝**`depth-replenishment-return-crosscorr-htf`**（量／深度回補半衰期 × r）。

---

## 3）證據

- `research/evidence/thick_edge_resilience_half_life_abs_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/resilience_half_life_abs_return_crosscorr_htf_v1.py`／`resilience_half_life_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/resilience-half-life-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/280 （stack on #279）
- 手交 ts_hk：`2026-12-11 05:54:59`
