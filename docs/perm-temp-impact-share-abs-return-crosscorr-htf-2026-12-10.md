# 百倍所需厚邊搜尋 — perm-temp-impact-share-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 06:09（香港時間 UTC+8）  
Tracker：**AC-367**（父 **AC-131**；上游 PTIS×r 過閘抬升後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ PTISRC**；**≠ PTIS climax**；**≠ TIDARC／TIDRC**；**≠ DRARC／DRRC**；**≠ RHARC／RHRC**；**≠ Amihud**；**≠ QSARC／QSRC**；**≠ ESRSARC／ESRSRC**；**≠ MRARC／MRRC**；**≠ HSARC／HSRC**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ paused／假槓桿**。PTISRC 2／24 已抬可宣稱至 ≈0.2782%/日。  
※ 族名鎖定 **`perm-temp-impact-share-abs-return-crosscorr-htf`** — 永久／臨時衝擊份額 PTIS（PTIS_WIN=24；H1 PERM_H=12／H4=6）與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → PtisarcFade／With／Both。  
期望≠保證。

上游：perm-temp-impact-share-return-crosscorr-htf PASS_BELOW_0P61（2／24；疊加≈0.2782%/日；+0.0217pp）→ 本層。

---

## 一句

**族 `perm-temp-impact-share-abs-return-crosscorr-htf`（PTISARC：PTISARC_WIN=24；PTIS_WIN=24；H1 M=12／H4 M=6；lag-1 centered cross-corr of PTIS × abs mid |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → PtisarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本層無過閘線可疊加（抬升 0）。可宣稱維持先前 PTISRC 疊加 ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。PTIS×{r,|r|} 格完。※ 下一＝`impact-asymmetry-return-crosscorr-htf`（買賣永久殘餘份額不對稱 × r；≠ PTISARC／PTISRC；≠ PTIS／IAS climax；≠ Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×{r,|r|}／MRR×{r,|r|}／ES−RS×{r,|r|}／QS×{r,|r|}／RHL×{r,|r|}／DR×{r,|r|}／TID×{r,|r|}／PTIS×r／假槓桿；≠ PTISRC／PTIS climax／TIDARC／TIDRC／TID climax／DRARC／DRRC／RHARC／RHRC／QSARC／QSRC／ESRSARC／ESRSRC／MRARC／MRRC／HSARC／HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 本層疊加抬升 | **0** |
| 可宣稱主測 | **≈0.2782%/日**（維持 PTISRC；本層唔抬） |
| 相對 0.61% | **差 ≈2.20×** |

失敗標籤：`e_is_nonpos`×18；`e_oos_nonpos`×17；`n_is`×12；`is_ratio`×5；`oos_keep`×5；`e_is_knife`×1。

近失：全 H1 **已過 n_is≥100**；**XAU H4 Fade／Both** e_is≈+0.539、e_oos≈+0.186 — 敗 n_is=34＋oos_keep=0.345；GBP H1 With e_is≈+0.017（刀鋒）＋is_ratio=0.477；XAU H1 With e_is≈+0.176 但 e_oos 負。

診斷（凍結 knob、唔改閘）：
- **機制有真實 PTIS×|r| 互相關＋淡化**（geom 過閘；≠ PTISRC；≠ PTIS climax；≠ TIDARC；≠ Amihud）。
- 全 H1 過樣本閘；近失敗喺邊／oos_keep／is_ratio／H4 樣本。**唔**改閘／knob。

讀法：機制＝永久／臨時衝擊份額與滯後絕對 mid 回報互相關；≠ PTIS×r、≠ PTIS 強度水平高潮、≠ TID×{r,|r|}、≠ Amihud |r|/V。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。PTIS×|r| 有結構且全 H1 過樣本閘，但邊／OOS／樣本牆。PTIS×{r,|r|} 格陣完。下一最短非同構＝**`impact-asymmetry-return-crosscorr-htf`**（買賣永久殘餘份額不對稱 × r）。

---

## 3）證據

- `research/evidence/thick_edge_perm_temp_impact_share_abs_return_crosscorr_htf_2026_12_10/`
- summary sha256：`29b972860a38933914904c22cbfd5ee27dc727d4852c7fefec0ab02e98c09c73`
- handoff sha256：`d3bad91e5f004a1a153ef1d6ebce13c35d57b80fd366c3b127069ce9eebb58b6`
- `lib/a6research/perm_temp_impact_share_abs_return_crosscorr_htf_v1.py`／`perm_temp_impact_share_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/perm-temp-impact-share-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/286 （stack on #285）
- 手交 ts_hk：`2026-12-11 06:09:28`
