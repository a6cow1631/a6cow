# 百倍所需厚邊搜尋 — impact-asymmetry-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 06:15（香港時間 UTC+8）  
Tracker：**AC-369**（父 **AC-131**；上游 IAS×r 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ IASRC**；**≠ IAS climax**；**≠ PTISARC／PTISRC**；**≠ TIDARC／TIDRC**；**≠ DRARC／DRRC**；**≠ RHARC／RHRC**；**≠ Amihud**；**≠ QSARC／QSRC**；**≠ ESRSARC／ESRSRC**；**≠ MRARC／MRRC**；**≠ HSARC／HSRC**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ paused／假槓桿**。IASRC 已耗盡。  
※ 族名鎖定 **`impact-asymmetry-abs-return-crosscorr-htf`** — 買賣永久殘餘份額不對稱 IAS（IAS_WIN=24；H1 PERM_H=12／H4=6）與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → IasarcFade／With／Both。  
期望≠保證。

上游：impact-asymmetry-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；IAS×r 完）→ 可宣稱維持 PTISRC 疊加 ≈0.2782%/日 → 本層。

---

## 一句

**族 `impact-asymmetry-abs-return-crosscorr-htf`（IASARC：IASARC_WIN=24；IAS_WIN=24；H1 M=12／H4 M=6；lag-1 centered cross-corr of IAS × abs mid |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → IasarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 1／24。本族袖疊加 session_order OOS≈0.2555%/日（相對 ortho base 抬升 −0.0010pp；solo≈0.0807%）。可宣稱維持先前 PTISRC ≈0.2782%/日（本層唔抬過該水位）。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`PASS_BELOW_0P61`。IAS×{r,|r|} 格完。※ 下一＝`impact-convexity-return-crosscorr-htf`（衝擊凸性 × r；≠ IASARC／IASRC；≠ IAS／ICX climax；≠ Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×{r,|r|}／MRR×{r,|r|}／ES−RS×{r,|r|}／QS×{r,|r|}／RHL×{r,|r|}／DR×{r,|r|}／TID×{r,|r|}／PTIS×{r,|r|}／IAS×r／假槓桿；≠ IASRC／IAS climax／PTISARC／PTISRC／TIDARC／TIDRC／DRARC／DRRC／RHARC／RHRC／QSARC／QSRC／ESRSARC／ESRSRC／MRARC／MRRC／HSARC／HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **1** |
| 本族袖疊加 | **≈0.2555%/日**（相對 ortho −0.0010pp） |
| 最佳 solo 過閘 | **≈0.0807%/日**（XAU H1 IasarcWith） |
| 可宣稱主測 | **≈0.2782%/日**（維持 PTISRC；本層唔抬過） |
| 相對 0.61% | **差 ≈2.20×** |

過閘線：`XAUUSD-IASARCHTF-H1-IasarcWith-L24-F6-W24-I24-M12-TS48` — n_is=116；e_is≈+0.211；e_oos≈+0.209；is_ratio≈1.01；oos_keep≈0.99。

失敗標籤：`e_oos_nonpos`×21；`e_is_nonpos`×17；`n_is`×12；`oos_keep`×6；`e_is_knife`×2。

近失：XAU H4 Fade／Both e_is≈+0.749、e_oos≈+0.032 — 敗 n_is=30＋oos_keep=0.042。

診斷（凍結 knob、唔改閘）：
- **機制有真實 IAS×|r| 互相關＋淡化**（geom 過閘；1 線過 IS-stable；≠ IASRC；≠ IAS climax；≠ PTISARC；≠ Amihud）。
- 本族疊加略低於 ortho；唔超過 PTISRC 可宣稱水位。**唔**改閘／knob。

讀法：機制＝買賣永久殘餘份額不對稱與滯後絕對 mid 回報互相關；≠ IAS×r、≠ IAS 強度水平高潮、≠ PTIS 水平份額、≠ Amihud |r|/V。

---

## 2）判定

**`PASS_BELOW_0P61`**。IAS×|r| 有結構且 1 線過閘，但疊加仍≪0.61%、唔抬過 PTISRC 水位。IAS×{r,|r|} 格陣完。下一最短非同構＝**`impact-convexity-return-crosscorr-htf`**（衝擊凸性 × r）。

---

## 3）證據

- `research/evidence/thick_edge_impact_asymmetry_abs_return_crosscorr_htf_2026_12_10/`
- summary sha256：`b24aef78cae9b8afc8f844304f489372b916a986654f94181ebf6ff506dd6d5f`
- handoff sha256：`5226e8a968256b407059f11860a259c19db770cd7f57220896b9e0f78004975f`
- `lib/a6research/impact_asymmetry_abs_return_crosscorr_htf_v1.py`／`impact_asymmetry_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/impact-asymmetry-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/288 （stack on #287）
- 手交 ts_hk：`2026-12-11 06:15:07`
