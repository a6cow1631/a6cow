# 百倍所需厚邊搜尋 — large-trade-count-share-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 07:13（香港時間 UTC+8）  
Tracker：**AC-389**（父 **AC-131**；上游 LTCSRC 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ LTCSRC**；**≠ SLTSARC／SLTSRC**；**≠ LTSARC／LTSRC**；**≠ TSARC／TSRC**；**≠ LTS／SLTS／LTCS／TS／TD climax**；**≠ TDARC／TDRC**；**≠ Amihud**；**≠ QDARC／QDRC**；**≠ QARARC／QARRC**；**≠ TQRARC／TQRRC**；**≠ ITSARC／ITSRC**；**≠ ICXARC／ICXRC**；**≠ IASARC／IASRC**；**≠ PTISARC／PTISRC**；**≠ TIDARC／TIDRC**；**≠ DRARC／DRRC**；**≠ RHARC／RHRC**；**≠ QSARC／QSRC**；**≠ ESRSARC／ESRSRC**；**≠ MRARC／MRRC**；**≠ HSARC／HSRC**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ paused／假槓桿**。LTCSRC 已耗盡。  
※ 族名鎖定 **`large-trade-count-share-abs-return-crosscorr-htf`** — 大單成交筆數份額 LTCS=n(large)/n(trades)（LTCS_WIN=24；VOL_FLOOR=1.0；LARGE_K=1.5）與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → LtcsarcFade／With／Both。  
期望≠保證。

上游：large-trade-count-share-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；LTCS×r 完）→ 可宣稱維持 PTISRC 疊加 ≈0.2782%/日 → 本層。

---

## 一句

**族 `large-trade-count-share-abs-return-crosscorr-htf`（LTCSARC：LTCSARC_WIN=24；LTCS_WIN=24；VOL_FLOOR=1.0；LARGE_K=1.5；lag-1 centered cross-corr of LTCS × abs mid |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → LtcsarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`signed-large-trade-count-share-return-crosscorr-htf`（SLTCS × r；≠ LTCSARC；≠ LTCSRC；≠ SLTSARC／SLTSRC；≠ LTSARC／LTSRC；≠ TSARC／TSRC；≠ LTS／SLTS／LTCS／TS／TD climax；≠ TDARC／TDRC；≠ Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×{r,|r|}／MRR×{r,|r|}／ES−RS×{r,|r|}／QS×{r,|r|}／RHL×{r,|r|}／DR×{r,|r|}／TID×{r,|r|}／PTIS×{r,|r|}／IAS×{r,|r|}／ICX×{r,|r|}／ITS×{r,|r|}／TQR×{r,|r|}／QAR×{r,|r|}／QD×{r,|r|}／TD×{r,|r|}／TS×{r,|r|}／LTS×{r,|r|}／SLTS×{r,|r|}／LTCS×r／TS／LTS／SLTS／LTCS climax／假槓桿；≠ LTCSRC／SLTSARC／SLTSRC／LTSARC／LTSRC／TSARC／TSRC／TDARC／TDRC／TD／TS／LTS／SLTS／LTCS climax／QDARC／QDRC／QARARC／QARRC／TQRARC／TQRRC／ITSARC／ITSRC／ICXARC／ICXRC／IASARC／IASRC／PTISARC／PTISRC／TIDARC／TIDRC／DRARC／DRRC／RHARC／RHRC／QSARC／QSRC／ESRSARC／ESRSRC／MRARC／MRRC／HSARC／HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Amihud／Roll）。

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

失敗標籤：`e_is_nonpos`×20；`n_is`×18；`e_oos_nonpos`×16；`is_ratio`×5；`oos_keep`×3。

近失：`XAGUSD-LTCSARCHTF-H4-LtcsarcWith`（n_is=23；e_is≈+0.318；e_oos≈+0.507；is_ratio≈0.628；oos_keep≈1.59）— **僅**樣本牆 n_is＜100；其餘閘已過；**唔**放寬。  
次近：`GBPUSD-LTCSARCHTF-H1-LtcsarcWith`（n_is=110；e_is≈−0.030；e_oos≈−0.130）— 有樣本但雙邊 edge 負；**唔**放寬。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；LTCS×|r| 互相關可合成；≠ LTCSRC；≠ LTSRC／LTSARC／SLTSARC；≠ LTCS／LTS climax；≠ Amihud）。
- H1 有足夠樣本（GBP／EUR n_is≥101）但 edge 雙邊負；XAG H4 正 edge 卡樣本牆。**唔**改閘／knob。

讀法：機制＝大單成交筆數份額與滯後絕對 mid 回報互相關；≠ LTCSRC（有號 r）、≠ LTS 成交量份額×|r|、≠ LTCS 水平高潮、≠ Amihud |r|/V。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。LTCS×|r| 幾何成立但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。LTS×{r,|r|}＋SLTS×{r,|r|}＋LTCS×{r,|r|} 格耗盡。下一最短非同構＝**`signed-large-trade-count-share-return-crosscorr-htf`**（SLTCS × r）。

---

## 3）證據

- `research/evidence/thick_edge_large_trade_count_share_abs_return_crosscorr_htf_2026_12_10/`
- summary sha256：`9534631eef737a27da7f9d019ae250bc3439f5f24d7d3f17d8c6aa97b7315b1b`
- handoff sha256：`89db65ad79483d407fb3707f19b793508ea196c49641ea53a5f16aecf657ac06`
- `lib/a6research/large_trade_count_share_abs_return_crosscorr_htf_v1.py`／`large_trade_count_share_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/large-trade-count-share-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/308 （stack on #307）
- 手交 ts_hk：`2026-12-11 07:12:25`
- PAUSE：`LARGE_TRADE_COUNT_SHARE_ABS_RETURN_CROSSCORR_PAUSE`
