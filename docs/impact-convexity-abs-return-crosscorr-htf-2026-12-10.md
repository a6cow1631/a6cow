# 百倍所需厚邊搜尋 — impact-convexity-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 06:21（香港時間 UTC+8）  
Tracker：**AC-371**（父 **AC-131**；上游 ICX×r 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ ICXRC**；**≠ ICX climax**；**≠ IAS climax**；**≠ IASARC／IASRC**；**≠ Amihud**；**≠ PTISARC／PTISRC**；**≠ TIDARC／TIDRC**；**≠ DRARC／DRRC**；**≠ RHARC／RHRC**；**≠ QSARC／QSRC**；**≠ ESRSARC／ESRSRC**；**≠ MRARC／MRRC**；**≠ HSARC／HSRC**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ paused／假槓桿**。ICXRC 已耗盡。  
※ 族名鎖定 **`impact-convexity-abs-return-crosscorr-htf`** — 衝擊凸性 |κ|（ICX；ICX_WIN=24；H1 PERM_H=12／H4=6）與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → IcxarcFade／With／Both。  
期望≠保證。

上游：impact-convexity-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；ICX×r 完）→ 可宣稱維持 PTISRC 疊加 ≈0.2782%/日 → 本層。

---

## 一句

**族 `impact-convexity-abs-return-crosscorr-htf`（ICXARC：ICXARC_WIN=24；ICX_WIN=24；H1 M=12／H4 M=6；lag-1 centered cross-corr of ICX |κ| × abs mid |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → IcxarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。ICX×{r,|r|} 格完。※ 下一＝`impact-term-structure-return-crosscorr-htf`（永久衝擊期限結構 × r；≠ ICXARC／ICXRC；≠ ICX／ITS climax；≠ Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×{r,|r|}／MRR×{r,|r|}／ES−RS×{r,|r|}／QS×{r,|r|}／RHL×{r,|r|}／DR×{r,|r|}／TID×{r,|r|}／PTIS×{r,|r|}／IAS×{r,|r|}／ICX×r／假槓桿；≠ ICXRC／ICX climax／IAS climax／IASARC／IASRC／PTISARC／PTISRC／TIDARC／TIDRC／DRARC／DRRC／RHARC／RHRC／QSARC／QSRC／ESRSARC／ESRSRC／MRARC／MRRC／HSARC／HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Amihud／Roll）。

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

失敗標籤：`n_is`×24；`e_is_nonpos`×19；`e_oos_nonpos`×17；`is_ratio`×5；`oos_keep`×4。

近失：XAU H4 With — e_is≈+0.199、e_oos≈+0.384 — 敗 n_is=17＋is_ratio≈0.518。XAU H1 Fade — e_is≈+0.381、e_oos≈+0.079 — 敗 n_is=54＋oos_keep≈0.208。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；ICX×|r| 互相關可合成；≠ ICXRC；≠ ICX climax；≠ IASARC；≠ Amihud）。
- 實盤 24 格全敗於 n_is／符號穩定性；**唔**改閘／knob。

讀法：機制＝衝擊凸性 |κ| 與滯後絕對 mid 回報互相關；≠ ICX×r、≠ ICX 強度水平高潮、≠ IAS×|r|、≠ Amihud |r|/V。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。ICX×|r| 有結構但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。ICX×{r,|r|} 格陣完。下一最短非同構＝**`impact-term-structure-return-crosscorr-htf`**（永久衝擊期限結構 × r）。

---

## 3）證據

- `research/evidence/thick_edge_impact_convexity_abs_return_crosscorr_htf_2026_12_10/`
- summary sha256：`08b1ed6182743e78eb9713bf34bbdfe62969f129c6d5210be83d84391ef3215a`
- handoff sha256：`7dacd76a6a65b9becfe72fe57e8c129466b623849c35f10c8842f9b833b3ee38`
- `lib/a6research/impact_convexity_abs_return_crosscorr_htf_v1.py`／`impact_convexity_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/impact-convexity-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/290 （stack on #289）
- 手交 ts_hk：`2026-12-11 06:21:05`
- PAUSE：`IMPACT_CONVEXITY_ABS_RETURN_CROSSCORR_PAUSE` + `IMPACT_CONVEXITY_RETURN_CROSSCORR_LATTICE_PAUSE`
