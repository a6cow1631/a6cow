# 百倍所需厚邊搜尋 — depth-replenishment-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 05:57（香港時間 UTC+8）  
Tracker：**AC-362**（父 **AC-131**；上游 RHL×{r,|r|} 格耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ RHARC／RHRC**；**≠ RHL climax**；**≠ DR climax**；**≠ Amihud**；**≠ QSARC／QSRC**；**≠ ESRSARC／ESRSRC**；**≠ MRARC／MRRC**；**≠ HSARC／HSRC**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ paused／假槓桿**。RHL×{r,|r|} 格已耗盡。  
※ 族名鎖定 **`depth-replenishment-return-crosscorr-htf`** — 薄簿量／深度回補半衰期強度 DR（DR_WIN=24；H1 DR_MAX=12／H4=6）與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → DrrcFade／With／Both。  
期望≠保證。

上游：resilience-half-life-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；RHL×{r,|r|} 完）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `depth-replenishment-return-crosscorr-htf`（DRRC：DRRC_WIN=24；DR_WIN=24；H1 M=12／H4 M=6；lag-1 centered cross-corr of DR × signed mid r；|ρ|≥CLIMAX_MULT·mean 後淡化 → DrrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`depth-replenishment-abs-return-crosscorr-htf`（DR×|r|；≠ DRRC；≠ DR climax；≠ RHARC／RHRC；≠ Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×{r,|r|}／MRR×{r,|r|}／ES−RS×{r,|r|}／QS×{r,|r|}／RHL×{r,|r|}／假槓桿；≠ RHARC／RHRC／RHL climax／DR climax／QSARC／QSRC／ESRSARC／ESRSRC／MRARC／MRRC／HSARC／HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`e_is_nonpos`×16；`e_oos_nonpos`×17；`n_is`×12；`oos_keep`×4；`is_ratio`×3。

近失：多 H1 **已過 n_is≥100**（EUR 141／GBP 154／XAU 123／XAG 140）但邊非正；GBP H4 Fade／Both e_is≈+0.308、e_oos≈+0.240、oos_keep≈0.78 但 n_is=24；XAU H1 With e_is≈+0.087 但 OOS 非正。

診斷（凍結 knob、唔改閘）：
- **機制有真實 DR×r 互相關＋淡化**（geom 過閘；≠ RHRC／RHARC；≠ DR climax；≠ Amihud）。
- 多 H1 格過樣本閘，敗喺邊／OOS。**唔**改閘／knob。

讀法：機制＝薄簿量／深度回補半衰期與滯後有號 mid 回報互相關；≠ DR 強度水平高潮、≠ RHL 範圍恢復半衰期、≠ Amihud |r|/V。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。DR×r 有結構且多 H1 過樣本閘，但邊／OOS 牆。下一最短非同構＝**`depth-replenishment-abs-return-crosscorr-htf`**（DR×|r|）。

---

## 3）證據

- `research/evidence/thick_edge_depth_replenishment_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/depth_replenishment_return_crosscorr_htf_v1.py`／`depth_replenishment_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/depth-replenishment-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/281 （stack on #280）
- 手交 ts_hk：`2026-12-11 05:57:04`
