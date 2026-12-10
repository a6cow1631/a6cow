# 百倍所需厚邊搜尋 — large-trade-share-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 07:02（香港時間 UTC+8）  
Tracker：**AC-385**（父 **AC-131**；上游 LTSRC 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ LTSRC**；**≠ TSARC／TSRC**；**≠ LTS climax**；**≠ TS climax**；**≠ TD climax**；**≠ TDARC／TDRC**；**≠ Amihud**；**≠ QDARC／QDRC**；**≠ QARARC／QARRC**；**≠ TQRARC／TQRRC**；**≠ ITSARC／ITSRC**；**≠ ICXARC／ICXRC**；**≠ IASARC／IASRC**；**≠ PTISARC／PTISRC**；**≠ TIDARC／TIDRC**；**≠ DRARC／DRRC**；**≠ RHARC／RHRC**；**≠ QSARC／QSRC**；**≠ ESRSARC／ESRSRC**；**≠ MRARC／MRRC**；**≠ HSARC／HSRC**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ paused／假槓桿**。LTSRC 已耗盡。  
※ 族名鎖定 **`large-trade-share-abs-return-crosscorr-htf`** — 大單成交量份額 LTS=sum(V｜V≥LARGE_K·μ)/sum(V)（LTS_WIN=24；VOL_FLOOR=1.0；LARGE_K=1.5）與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → LtsarcFade／With／Both。  
期望≠保證。

上游：large-trade-share-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；LTS×r 完）→ 可宣稱維持 PTISRC 疊加 ≈0.2782%/日 → 本層。

---

## 一句

**族 `large-trade-share-abs-return-crosscorr-htf`（LTSARC：LTSARC_WIN=24；LTS_WIN=24；VOL_FLOOR=1.0；LARGE_K=1.5；lag-1 centered cross-corr of LTS × abs mid |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → LtsarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`signed-large-trade-share-return-crosscorr-htf`（SLTS × r；≠ LTSARC；≠ LTSRC；≠ TSARC／TSRC；≠ LTS／TS／TD climax；≠ TDARC／TDRC；≠ Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×{r,|r|}／MRR×{r,|r|}／ES−RS×{r,|r|}／QS×{r,|r|}／RHL×{r,|r|}／DR×{r,|r|}／TID×{r,|r|}／PTIS×{r,|r|}／IAS×{r,|r|}／ICX×{r,|r|}／ITS×{r,|r|}／TQR×{r,|r|}／QAR×{r,|r|}／QD×{r,|r|}／TD×{r,|r|}／TS×{r,|r|}／LTS×r／TS climax／LTS climax／TSD／TSS／TSK／QRI×{r,|r|}／假槓桿；≠ LTSRC／TSARC／TSRC／TDARC／TDRC／TD climax／TS climax／LTS climax／QDARC／QDRC／QARARC／QARRC／TQRARC／TQRRC／ITSARC／ITSRC／ICXARC／ICXRC／IASARC／IASRC／PTISARC／PTISRC／TIDARC／TIDRC／DRARC／DRRC／RHARC／RHRC／QSARC／QSRC／ESRSARC／ESRSRC／MRARC／MRRC／HSARC／HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Amihud／Roll）。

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

失敗標籤：`n_is`×21；`e_is_nonpos`×19；`e_oos_nonpos`×18；`is_ratio`×4；`oos_keep`×3；`e_is_knife`×1。

近失：`XAUUSD-LTSARCHTF-H1-LtsarcFade`（n_is=78；e_is≈+0.087；e_oos≈+0.114；is_ratio≈0.760；oos_keep≈1.32）— **僅**樣本牆 n_is＜100；其餘閘已過；**唔**放寬。  
次近：`GBPUSD-LTSARCHTF-H1-LtsarcWith`（n_is=108；e_is≈−0.214；e_oos≈−0.126）— 有樣本但雙邊 edge 負；**唔**放寬。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；LTS×|r| 互相關可合成；≠ LTSRC；≠ TSRC／TSARC；≠ TDARC；≠ LTS／TS climax；≠ Amihud）。
- XAU Fade／Both 差 n_is≈22 即過閘；屬樣本牆，**唔**改閘／knob。

讀法：機制＝大單成交量份額與滯後絕對 mid 回報互相關；≠ LTSRC（有號 r）、≠ LTS 水平高潮、≠ TS 條件均值×|r|、≠ Amihud |r|/V。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。LTS×|r| 幾何成立但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。LTS×{r,|r|} 格耗盡。下一最短非同構＝**`signed-large-trade-share-return-crosscorr-htf`**（SLTS × r）。

---

## 3）證據

- `research/evidence/thick_edge_large_trade_share_abs_return_crosscorr_htf_2026_12_10/`
- summary sha256：`53937f60490cb3a28baad0b55cfdf96ae4490e09f35a7585285b86a9c59f5e97`
- handoff sha256：`e813e13b354fb93a8d647d65e075cc6d78c8acddf43ac1b05f5534ecfd0fd7fd`
- `lib/a6research/large_trade_share_abs_return_crosscorr_htf_v1.py`／`large_trade_share_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/large-trade-share-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/304 （stack on #303）
- 手交 ts_hk：`2026-12-11 07:01:07`
- PAUSE：`LARGE_TRADE_SHARE_ABS_RETURN_CROSSCORR_PAUSE`
