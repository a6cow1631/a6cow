# 百倍所需厚邊搜尋 — depth-replenishment-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 05:59（香港時間 UTC+8）  
Tracker：**AC-363**（父 **AC-131**；上游 DR×r 格耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ DRRC**；**≠ DR climax**；**≠ RHARC／RHRC**；**≠ Amihud**；**≠ QSARC／QSRC**；**≠ ESRSARC／ESRSRC**；**≠ MRARC／MRRC**；**≠ HSARC／HSRC**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ paused／假槓桿**。DRRC 已耗盡。  
※ 族名鎖定 **`depth-replenishment-abs-return-crosscorr-htf`** — 薄簿量／深度回補半衰期強度 DR（DR_WIN=24；H1 DR_MAX=12／H4=6）與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → DrarcFade／With／Both。  
期望≠保證。

上游：depth-replenishment-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；DR×r 完）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `depth-replenishment-abs-return-crosscorr-htf`（DRARC：DRARC_WIN=24；DR_WIN=24；H1 M=12／H4 M=6；lag-1 centered cross-corr of DR × abs mid |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → DrarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。DR×{r,|r|} 格完。※ 下一＝`temp-impact-decay-return-crosscorr-htf`（臨時 mid 位移衰減 × r；≠ DRARC／DRRC；≠ DR climax；≠ TID climax；≠ Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×{r,|r|}／MRR×{r,|r|}／ES−RS×{r,|r|}／QS×{r,|r|}／RHL×{r,|r|}／DR×r／假槓桿；≠ DRRC／DR climax／RHARC／RHRC／QSARC／QSRC／ESRSARC／ESRSRC／MRARC／MRRC／HSARC／HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`e_oos_nonpos`×16；`e_is_nonpos`×14；`n_is`×12；`oos_keep`×6；`is_ratio`×6。

近失：多 H1 **已過 n_is≥100**（EUR 115／GBP 101／XAU 125／XAG 120）；**XAU H1 Fade／Both** e_is≈+0.136、e_oos≈+0.278、oos_keep≈2.05、n_is=125 — **僅敗 is_ratio=0.488＜0.6**；GBP H4 Fade／Both e_is／e_oos 正但 n_is=23。

診斷（凍結 knob、唔改閘）：
- **機制有真實 DR×|r| 互相關＋淡化**（geom 過閘；≠ DRRC；≠ DR climax；≠ RHARC；≠ Amihud）。
- 多 H1 過樣本閘；近失敗喺 is_ratio／邊／OOS。**唔**改閘／knob。

讀法：機制＝薄簿量／深度回補半衰期與滯後絕對 mid 回報互相關；≠ DR×r、≠ DR 強度水平高潮、≠ RHL、≠ Amihud |r|/V。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。DR×|r| 有結構且多 H1 過樣本閘，但 is_ratio／邊／OOS 牆。DR×{r,|r|} 格陣完。下一最短非同構＝**`temp-impact-decay-return-crosscorr-htf`**（臨時 mid 位移衰減 × r）。

---

## 3）證據

- `research/evidence/thick_edge_depth_replenishment_abs_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/depth_replenishment_abs_return_crosscorr_htf_v1.py`／`depth_replenishment_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/depth-replenishment-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/282 （stack on #281）
- 手交 ts_hk：`2026-12-11 05:59:04`
