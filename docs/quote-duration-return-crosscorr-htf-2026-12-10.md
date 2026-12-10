# 百倍所需厚邊搜尋 — quote-duration-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 06:39（香港時間 UTC+8）  
Tracker：**AC-378**（父 **AC-131**；上游 QAR×{r,|r|} 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ QARARC／QARRC**；**≠ QAR climax**；**≠ QD climax**；**≠ QARC**；**≠ TQRARC／TQRRC**；**≠ Amihud**；**≠ ITSARC／ITSRC**；**≠ ICXARC／ICXRC**；**≠ IASARC／IASRC**；**≠ PTISARC／PTISRC**；**≠ TIDARC／TIDRC**；**≠ DRARC／DRRC**；**≠ RHARC／RHRC**；**≠ QSARC／QSRC**；**≠ ESRSARC／ESRSRC**；**≠ MRARC／MRRC**；**≠ HSARC／HSRC**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ paused／假槓桿**。QAR×{r,|r|} 格已耗盡。  
※ 族名鎖定 **`quote-duration-return-crosscorr-htf`** — mid 修訂間平均等待 QD=mean(completed gaps)／open wait（QD_WIN=24；REV_FLOOR=1e-5）與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → QdrcFade／With／Both。  
期望≠保證。

上游：quote-arrival-rate-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；QAR×{r,|r|} 完）→ 可宣稱維持 PTISRC 疊加 ≈0.2782%/日 → 本層。

---

## 一句

**族 `quote-duration-return-crosscorr-htf`（QDRC：QDRC_WIN=24；QD_WIN=24；REV_FLOOR=1e-5；lag-1 centered cross-corr of QD × signed mid r；|ρ|≥CLIMAX_MULT·mean 後淡化 → QdrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`quote-duration-abs-return-crosscorr-htf`（QD × |r|；≠ QDRC；≠ QD／QAR climax；≠ QARARC／QARRC；≠ QARC；≠ Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×{r,|r|}／MRR×{r,|r|}／ES−RS×{r,|r|}／QS×{r,|r|}／RHL×{r,|r|}／DR×{r,|r|}／TID×{r,|r|}／PTIS×{r,|r|}／IAS×{r,|r|}／ICX×{r,|r|}／ITS×{r,|r|}／TQR×{r,|r|}／QAR×{r,|r|}／QRI×{r,|r|}／QARC／假槓桿；≠ QARARC／QARRC／QAR climax／QD climax／QARC／TQRARC／TQRRC／ITSARC／ITSRC／ICXARC／ICXRC／IASARC／IASRC／PTISARC／PTISRC／TIDARC／TIDRC／DRARC／DRRC／RHARC／RHRC／QSARC／QSRC／ESRSARC／ESRSRC／MRARC／MRRC／HSARC／HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Amihud／Roll）。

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

失敗標籤：`n_is`×21；`e_oos_nonpos`×19；`e_is_nonpos`×15；`oos_keep`×4；`is_ratio`×2。

近失：XAU H1 Fade — n_is=33、e_is≈+0.442、e_oos≈+0.366、is_ratio≈1.21、oos_keep≈0.827 — 敗 **僅** n_is＜100。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；QD×r 互相關可合成；≠ QARRC／QARARC；≠ QARC；≠ QD climax；≠ Amihud）。
- 實盤 24 格全敗；近失 e／is_ratio／oos_keep 全過，樣本牆。**唔**改閘／knob。

讀法：機制＝mid 修訂間平均等待時間與滯後有號 mid 回報互相關；≠ QD 水平高潮、≠ QAR 計數到達率×r、≠ QARC 二進制 κ×r、≠ Amihud |r|/V。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。QD×r 有結構但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。下一最短非同構＝**`quote-duration-abs-return-crosscorr-htf`**（QD × |r|）。

---

## 3）證據

- `research/evidence/thick_edge_quote_duration_return_crosscorr_htf_2026_12_10/`
- summary sha256：`fdd430c51c67d6ab7ea7c269f431bef5cc40a6c6cc8246bd1e500ca83f260def`
- handoff sha256：`1be8991bc381eb21cb9df9f9c6a8e28a25db0df3a69db0601cf2fd1d145c8991`
- `lib/a6research/quote_duration_return_crosscorr_htf_v1.py`／`quote_duration_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/quote-duration-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/297 （stack on #296）
- 手交 ts_hk：`2026-12-11 06:39:56`
- PAUSE：`QUOTE_DURATION_RETURN_CROSSCORR_PAUSE`
