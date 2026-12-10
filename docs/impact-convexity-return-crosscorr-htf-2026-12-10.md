# 百倍所需厚邊搜尋 — impact-convexity-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 06:18（香港時間 UTC+8）  
Tracker：**AC-370**（父 **AC-131**；上游 IAS×{r,|r|} 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ IASARC／IASRC**；**≠ IAS climax**；**≠ ICX climax**；**≠ Amihud**；**≠ PTISARC／PTISRC**；**≠ TIDARC／TIDRC**；**≠ DRARC／DRRC**；**≠ RHARC／RHRC**；**≠ QSARC／QSRC**；**≠ ESRSARC／ESRSRC**；**≠ MRARC／MRRC**；**≠ HSARC／HSRC**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ paused／假槓桿**。IAS×{r,|r|} 格已耗盡。  
※ 族名鎖定 **`impact-convexity-return-crosscorr-htf`** — 衝擊凸性 |κ|（ICX；ICX_WIN=24；H1 PERM_H=12／H4=6）與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → IcxrcFade／With／Both。  
期望≠保證。

上游：impact-asymmetry-abs-return-crosscorr-htf PASS_BELOW_0P61（1／24；IAS×{r,|r|} 完；本層唔抬過可宣稱）→ 可宣稱維持 PTISRC 疊加 ≈0.2782%/日 → 本層。

---

## 一句

**族 `impact-convexity-return-crosscorr-htf`（ICXRC：ICXRC_WIN=24；ICX_WIN=24；H1 M=12／H4 M=6；lag-1 centered cross-corr of ICX |κ| × signed mid r；|ρ|≥CLIMAX_MULT·mean 後淡化 → IcxrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`impact-convexity-abs-return-crosscorr-htf`（衝擊凸性 × |r|；≠ ICXRC；≠ ICX／IAS climax；≠ IASARC／IASRC；≠ Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×{r,|r|}／MRR×{r,|r|}／ES−RS×{r,|r|}／QS×{r,|r|}／RHL×{r,|r|}／DR×{r,|r|}／TID×{r,|r|}／PTIS×{r,|r|}／IAS×{r,|r|}／假槓桿；≠ IASARC／IASRC／IAS climax／ICX climax／PTISARC／PTISRC／TIDARC／TIDRC／DRARC／DRRC／RHARC／RHRC／QSARC／QSRC／ESRSARC／ESRSRC／MRARC／MRRC／HSARC／HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Amihud／Roll）。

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

失敗標籤：`n_is`×24；`e_oos_nonpos`×20；`e_is_nonpos`×15；`oos_keep`×7；`is_ratio`×2。

近失：XAU H4 Fade／Both — e_is≈+0.070、e_oos≈+0.103、oos_keep≈1.47、is_ratio≈0.68 — 敗 **僅** n_is=17（差 83）。XAU H1 With e_is≈+0.345 但 e_oos≈−0.007＋n_is=45。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；ICX×r 互相關可合成；≠ IASRC／IASARC；≠ ICX climax level；≠ Amihud）。
- 實盤 24 格全敗於 n_is／符號穩定性；**唔**改閘／knob。

讀法：機制＝衝擊凸性 |κ| 與滯後有號 mid 回報互相關；≠ ICX 強度水平高潮、≠ IAS 買賣不對稱×{r,|r|}、≠ Amihud |r|/V。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。ICX×r 有結構但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。下一最短非同構＝**`impact-convexity-abs-return-crosscorr-htf`**（衝擊凸性 × |r|）。

---

## 3）證據

- `research/evidence/thick_edge_impact_convexity_return_crosscorr_htf_2026_12_10/`
- summary sha256：`6728fd06690a55407903927c576eb1b03502f17a347c525ad414b9bf482f7c47`
- handoff sha256：`58bf4384172926b5592ed26198f9cd5e83621ef51a57a3c2aae70a4305750d88`
- `lib/a6research/impact_convexity_return_crosscorr_htf_v1.py`／`impact_convexity_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/impact-convexity-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/289 （stack on #288）
- 手交 ts_hk：`2026-12-11 06:18:08`
- PAUSE：`IMPACT_CONVEXITY_RETURN_CROSSCORR_PAUSE`
