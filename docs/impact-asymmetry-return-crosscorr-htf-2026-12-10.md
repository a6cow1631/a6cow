# 百倍所需厚邊搜尋 — impact-asymmetry-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 06:12（香港時間 UTC+8）  
Tracker：**AC-368**（父 **AC-131**；上游 PTIS×{r,|r|} 格耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ PTISARC／PTISRC**；**≠ PTIS climax**；**≠ IAS climax**；**≠ TIDARC／TIDRC**；**≠ DRARC／DRRC**；**≠ RHARC／RHRC**；**≠ Amihud**；**≠ QSARC／QSRC**；**≠ ESRSARC／ESRSRC**；**≠ MRARC／MRRC**；**≠ HSARC／HSRC**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ paused／假槓桿**。PTIS×{r,|r|} 已耗盡。  
※ 族名鎖定 **`impact-asymmetry-return-crosscorr-htf`** — 買賣永久殘餘份額不對稱 IAS（IAS_WIN=24；H1 PERM_H=12／H4=6）與 signed mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → IasrcFade／With／Both。  
期望≠保證。

上游：perm-temp-impact-share-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；PTIS×{r,|r|} 完）→ 可宣稱維持 PTISRC 疊加 ≈0.2782%/日 → 本層。

---

## 一句

**族 `impact-asymmetry-return-crosscorr-htf`（IASRC：IASRC_WIN=24；IAS_WIN=24；H1 M=12／H4 M=6；lag-1 centered cross-corr of IAS × signed mid r；|ρ|≥CLIMAX_MULT·mean 後淡化 → IasrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本層無過閘線可疊加（抬升 0）。可宣稱維持 ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`impact-asymmetry-abs-return-crosscorr-htf`（IAS×|r|；≠ IASRC；≠ IAS climax；≠ PTISARC／PTISRC；≠ Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×{r,|r|}／MRR×{r,|r|}／ES−RS×{r,|r|}／QS×{r,|r|}／RHL×{r,|r|}／DR×{r,|r|}／TID×{r,|r|}／PTIS×{r,|r|}／假槓桿；≠ PTISARC／PTISRC／PTIS climax／IAS climax／TIDARC／TIDRC／DRARC／DRRC／RHARC／RHRC／QSARC／QSRC／ESRSARC／ESRSRC／MRARC／MRRC／HSARC／HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 本層疊加抬升 | **0** |
| 可宣稱主測 | **≈0.2782%/日**（維持 PTISRC；本層唔抬） |
| 相對 0.61% | **差 ≈2.20×** |

失敗標籤：`e_is_nonpos`×21；`e_oos_nonpos`×18；`n_is`×12；`is_ratio`×4；`oos_keep`×3；`e_is_knife`×1。

近失：全 H1 **已過 n_is≥100**；**XAU H4 Fade／Both** e_is≈+0.366、e_oos≈+0.077 — 敗 n_is=31＋oos_keep=0.210；XAU H1 With e_is≈+0.025（刀鋒）＋e_oos 負。

診斷（凍結 knob、唔改閘）：
- **機制有真實 IAS×r 互相關＋淡化**（geom 過閘；≠ IAS climax；≠ PTISARC／PTISRC；≠ Amihud）。
- 全 H1 過樣本閘；近失敗喺邊／oos_keep／H4 樣本。**唔**改閘／knob。

讀法：機制＝買賣永久殘餘份額不對稱與滯後 signed mid 回報互相關；≠ IAS 強度水平高潮、≠ PTIS 水平份額、≠ Amihud |r|/V。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。IAS×r 有結構且全 H1 過樣本閘，但邊／OOS 牆。下一最短非同構＝**`impact-asymmetry-abs-return-crosscorr-htf`**（IAS×|r|）。

---

## 3）證據

- `research/evidence/thick_edge_impact_asymmetry_return_crosscorr_htf_2026_12_10/`
- summary sha256：`323a4806956a1bb72743248e6104340dc82dc704f080e64f9ecd8d4edfbe4e71`
- handoff sha256：`2584fe7faabf8356327971fae0a3a06f32836e29ad33c21933accd42e380bbff`
- `lib/a6research/impact_asymmetry_return_crosscorr_htf_v1.py`／`impact_asymmetry_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/impact-asymmetry-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/287 （stack on #286）
- 手交 ts_hk：`2026-12-11 06:12:47`
