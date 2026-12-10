# 百倍所需厚邊搜尋 — impact-term-structure-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 06:25（香港時間 UTC+8）  
Tracker：**AC-373**（父 **AC-131**；上游 ITS×r 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ ITSRC**；**≠ ITS climax**；**≠ ICX climax**；**≠ ICXARC／ICXRC**；**≠ Amihud**；**≠ IASARC／IASRC**；**≠ PTISARC／PTISRC**；**≠ TIDARC／TIDRC**；**≠ DRARC／DRRC**；**≠ RHARC／RHRC**；**≠ QSARC／QSRC**；**≠ ESRSARC／ESRSRC**；**≠ MRARC／MRRC**；**≠ HSARC／HSRC**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ paused／假槓桿**。ITSRC 已耗盡。  
※ 族名鎖定 **`impact-term-structure-abs-return-crosscorr-htf`** — 永久衝擊期限結構 |τ|=|mean(π_S−π_L)|（ITS；ITS_WIN=24；H1 Hs=4／Hl=12；H4 Hs=2／Hl=6）與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → ItsarcFade／With／Both。  
期望≠保證。

上游：impact-term-structure-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；ITS×r 完）→ 可宣稱維持 PTISRC 疊加 ≈0.2782%/日 → 本層。

---

## 一句

**族 `impact-term-structure-abs-return-crosscorr-htf`（ITSARC：ITSARC_WIN=24；ITS_WIN=24；H1 Hs=4／Hl=12；H4 Hs=2／Hl=6；lag-1 centered cross-corr of ITS |τ| × abs mid |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → ItsarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。ITS×{r,|r|} 格完；衝擊份額幾何×{r,|r|} 格陣耗盡。※ 下一＝`trade-quote-ratio-return-crosscorr-htf`（成交／報價活動比 × r；≠ ITSARC／ITSRC；≠ ITS／QRI climax；≠ QRI×{r,|r|}；≠ Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×{r,|r|}／MRR×{r,|r|}／ES−RS×{r,|r|}／QS×{r,|r|}／RHL×{r,|r|}／DR×{r,|r|}／TID×{r,|r|}／PTIS×{r,|r|}／IAS×{r,|r|}／ICX×{r,|r|}／ITS×r／假槓桿；≠ ITSRC／ITS climax／ICX climax／ICXARC／ICXRC／IASARC／IASRC／PTISARC／PTISRC／TIDARC／TIDRC／DRARC／DRRC／RHARC／RHRC／QSARC／QSRC／ESRSARC／ESRSRC／MRARC／MRRC／HSARC／HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 本族袖疊加 | **無**（抬升 0；ortho≈0.2565%/日） |
| 最佳 solo 過閘 | **無** |
| 可宣稱主測 | **≈0.2782%/日**（維持 PTISRC） |
| 相對 0.61% | **差 ≈2.20×** |

失敗標籤：`e_is_nonpos`×19；`e_oos_nonpos`×16；`n_is`×15；`is_ratio`×7；`oos_keep`×4。

近失：XAU H1 With — n_is=114、e_is≈+0.106、e_oos≈+0.485 — 敗 **僅** is_ratio≈0.219＜0.6。GBP H4 With n_is=23 e_is≈+0.120。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；ITS×|r| 互相關可合成；≠ ITSRC；≠ ITS climax；≠ ICXARC；≠ Amihud）。
- 實盤 24 格全敗；近失已過 n_is 但 IS≪OOS。**唔**改閘／knob。

讀法：機制＝短／長永久殘餘份額差距與滯後絕對 mid 回報互相關；≠ ITS×r、≠ ITS 強度水平高潮、≠ ICX×|r|、≠ Amihud |r|/V。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。ITS×|r| 有結構但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。ITS×{r,|r|} 格陣完；衝擊份額幾何×{r,|r|}（TID／PTIS／IAS／ICX／ITS）耗盡。下一最短非同構＝**`trade-quote-ratio-return-crosscorr-htf`**（成交／報價活動比 × r）。

---

## 3）證據

- `research/evidence/thick_edge_impact_term_structure_abs_return_crosscorr_htf_2026_12_10/`
- summary sha256：`71acabd804d6d4d47b3c3ec6a4421fa6acabf130f864f62354bbf9601ff2a724`
- handoff sha256：`2da67fb13a86b9f25c8f9698e077a4ccd509c2e1ed67ee5056e37b149e23422c`
- `lib/a6research/impact_term_structure_abs_return_crosscorr_htf_v1.py`／`impact_term_structure_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/impact-term-structure-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/292 （stack on #291）
- 手交 ts_hk：`2026-12-11 06:25:50`
- PAUSE：`IMPACT_TERM_STRUCTURE_ABS_RETURN_CROSSCORR_PAUSE` + `IMPACT_TERM_STRUCTURE_RETURN_CROSSCORR_LATTICE_PAUSE` + `IMPACT_SHARE_GEOMETRY_RETURN_CROSSCORR_LATTICE_PAUSE`
