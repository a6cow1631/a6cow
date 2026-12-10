# 百倍所需厚邊搜尋 — signed-large-trade-share-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 07:08（香港時間 UTC+8）  
Tracker：**AC-387**（父 **AC-131**；上游 SLTSRC 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ SLTSRC**；**≠ LTSARC／LTSRC**；**≠ TSARC／TSRC**；**≠ LTS／SLTS／TS／TD climax**；**≠ TDARC／TDRC**；**≠ Amihud**；**≠ QDARC／QDRC**；**≠ QARARC／QARRC**；**≠ TQRARC／TQRRC**；**≠ ITSARC／ITSRC**；**≠ ICXARC／ICXRC**；**≠ IASARC／IASRC**；**≠ PTISARC／PTISRC**；**≠ TIDARC／TIDRC**；**≠ DRARC／DRRC**；**≠ RHARC／RHRC**；**≠ QSARC／QSRC**；**≠ ESRSARC／ESRSRC**；**≠ MRARC／MRRC**；**≠ HSARC／HSRC**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ paused／假槓桿**。SLTSRC 已耗盡。  
※ 族名鎖定 **`signed-large-trade-share-abs-return-crosscorr-htf`** — 有號大單成交量份額 SLTS=sum(sV｜V≥LARGE_K·μ)/sum(V)（SLTS_WIN=24；VOL_FLOOR=1.0；LARGE_K=1.5）與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → SltsarcFade／With／Both。  
期望≠保證。

上游：signed-large-trade-share-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；SLTS×r 完）→ 可宣稱維持 PTISRC 疊加 ≈0.2782%/日 → 本層。

---

## 一句

**族 `signed-large-trade-share-abs-return-crosscorr-htf`（SLTSARC：SLTSARC_WIN=24；SLTS_WIN=24；VOL_FLOOR=1.0；LARGE_K=1.5；lag-1 centered cross-corr of SLTS × abs mid |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → SltsarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`large-trade-count-share-return-crosscorr-htf`（LTCS × r；≠ SLTSARC；≠ SLTSRC；≠ LTSARC／LTSRC；≠ TSARC／TSRC；≠ LTS／SLTS／TS／TD climax；≠ TDARC／TDRC；≠ Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×{r,|r|}／MRR×{r,|r|}／ES−RS×{r,|r|}／QS×{r,|r|}／RHL×{r,|r|}／DR×{r,|r|}／TID×{r,|r|}／PTIS×{r,|r|}／IAS×{r,|r|}／ICX×{r,|r|}／ITS×{r,|r|}／TQR×{r,|r|}／QAR×{r,|r|}／QD×{r,|r|}／TD×{r,|r|}／TS×{r,|r|}／LTS×{r,|r|}／SLTS×r／TS／LTS／SLTS climax／假槓桿；≠ SLTSRC／LTSARC／LTSRC／TSARC／TSRC／TDARC／TDRC／TD／TS／LTS／SLTS climax／QDARC／QDRC／QARARC／QARRC／TQRARC／TQRRC／ITSARC／ITSRC／ICXARC／ICXRC／IASARC／IASRC／PTISARC／PTISRC／TIDARC／TIDRC／DRARC／DRRC／RHARC／RHRC／QSARC／QSRC／ESRSARC／ESRSRC／MRARC／MRRC／HSARC／HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Amihud／Roll）。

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

失敗標籤：`e_oos_nonpos`×19；`n_is`×18；`e_is_nonpos`×17；`oos_keep`×6；`is_ratio`×4。

近失：`XAUUSD-SLTSARCHTF-H4-SltsarcWith`（n_is=32；e_is≈+0.130；e_oos≈+0.193；is_ratio≈0.674；oos_keep≈1.48）— **僅**樣本牆 n_is＜100；其餘閘已過；**唔**放寬。  
次近：`XAUUSD-SLTSARCHTF-H1-SltsarcFade`（n_is=93；e_is≈+0.057；e_oos≈−0.070；oos_keep≈−1.22）— 近樣本牆但 OOS 翻負；**唔**放寬。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；SLTS×|r| 互相關可合成；≠ SLTSRC；≠ LTSRC／LTSARC；≠ SLTS／LTS climax；≠ Amihud）。
- H1 有足夠樣本（XAG／GBP n_is≥107）但 edge 雙邊負；XAU H4 正 edge 卡樣本牆。**唔**改閘／knob。

讀法：機制＝有號大單成交量份額與滯後絕對 mid 回報互相關；≠ SLTSRC（有號 r）、≠ LTS 無號×|r|、≠ SLTS 水平高潮、≠ Amihud |r|/V。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。SLTS×|r| 幾何成立但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。LTS×{r,|r|}＋SLTS×{r,|r|} 格耗盡。下一最短非同構＝**`large-trade-count-share-return-crosscorr-htf`**（LTCS × r）。

---

## 3）證據

- `research/evidence/thick_edge_signed_large_trade_share_abs_return_crosscorr_htf_2026_12_10/`
- summary sha256：`b52265455b0a3518a716ccc744b5716890926a304046ac1a45b32f8edbd9d9dd`
- handoff sha256：`b84aca8daa2f687855f272cc49eea4f05e64ac31c1cc604a9469c9f8d1be93ff`
- `lib/a6research/signed_large_trade_share_abs_return_crosscorr_htf_v1.py`／`signed_large_trade_share_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/signed-large-trade-share-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/306 （stack on #305）
- 手交 ts_hk：`2026-12-11 07:07:17`
- PAUSE：`SIGNED_LARGE_TRADE_SHARE_ABS_RETURN_CROSSCORR_PAUSE`
