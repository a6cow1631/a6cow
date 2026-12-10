# 百倍所需厚邊搜尋 — large-trade-share-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 06:58（香港時間 UTC+8）  
Tracker：**AC-384**（父 **AC-131**；上游 TSARC 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ TSARC／TSRC**；**≠ LTS climax**；**≠ TS climax**；**≠ TD climax**；**≠ TDARC／TDRC**；**≠ Amihud**；**≠ trade-size-dispersion／skew／kurtosis**；**≠ QDARC／QDRC**；**≠ QARARC／QARRC**；**≠ TQRARC／TQRRC**；**≠ ITSARC／ITSRC**；**≠ ICXARC／ICXRC**；**≠ IASARC／IASRC**；**≠ PTISARC／PTISRC**；**≠ TIDARC／TIDRC**；**≠ DRARC／DRRC**；**≠ RHARC／RHRC**；**≠ QSARC／QSRC**；**≠ ESRSARC／ESRSRC**；**≠ MRARC／MRRC**；**≠ HSARC／HSRC**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ paused／假槓桿**。TS×{r,|r|} 格已耗盡。  
※ 族名鎖定 **`large-trade-share-return-crosscorr-htf`** — 大單成交量份額 LTS=sum(V｜V≥LARGE_K·μ)/sum(V)（LTS_WIN=24；VOL_FLOOR=1.0；LARGE_K=1.5）與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → LtsrcFade／With／Both。  
期望≠保證。

上游：trade-size-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；TS×{r,|r|} 完）→ 可宣稱維持 PTISRC 疊加 ≈0.2782%/日 → 本層。

---

## 一句

**族 `large-trade-share-return-crosscorr-htf`（LTSRC：LTSRC_WIN=24；LTS_WIN=24；VOL_FLOOR=1.0；LARGE_K=1.5；lag-1 centered cross-corr of LTS × signed mid r；|ρ|≥CLIMAX_MULT·mean 後淡化 → LtsrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`large-trade-share-abs-return-crosscorr-htf`（LTS × |r|；≠ LTSRC；≠ TSARC／TSRC；≠ LTS／TS／TD climax；≠ TDARC／TDRC；≠ Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×{r,|r|}／MRR×{r,|r|}／ES−RS×{r,|r|}／QS×{r,|r|}／RHL×{r,|r|}／DR×{r,|r|}／TID×{r,|r|}／PTIS×{r,|r|}／IAS×{r,|r|}／ICX×{r,|r|}／ITS×{r,|r|}／TQR×{r,|r|}／QAR×{r,|r|}／QD×{r,|r|}／TD×{r,|r|}／TS×{r,|r|}／TS climax／TSD／TSS／TSK／LTS climax／QRI×{r,|r|}／假槓桿；≠ TSARC／TSRC／TDARC／TDRC／TD climax／TS climax／LTS climax／TSD／TSS／TSK／QDARC／QDRC／QARARC／QARRC／TQRARC／TQRRC／ITSARC／ITSRC／ICXARC／ICXRC／IASARC／IASRC／PTISARC／PTISRC／TIDARC／TIDRC／DRARC／DRRC／RHARC／RHRC／QSARC／QSRC／ESRSARC／ESRSRC／MRARC／MRRC／HSARC／HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Amihud／Roll）。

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

失敗標籤：`n_is`×21；`e_is_nonpos`×17；`e_oos_nonpos`×17；`is_ratio`×7；`oos_keep`×5；`e_is_knife`×2。

近失：`XAUUSD-LTSRCHTF-H1-LtsrcFade`（n_is=90；e_is≈+0.021；e_oos≈+0.178；is_ratio≈0.118）— 樣本牆＋e_is 刀口＋IS≪OOS；**唔**放寬。  
次近：`GBPUSD-LTSRCHTF-H1-LtsrcWith`（n_is=106；e_is≈+0.061；e_oos≈−0.373；oos_keep≈−6.14）— IS 正但 OOS 翻負；**唔**放寬。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；LTS×r 互相關可合成；≠ TSRC／TSARC；≠ TDRC／TDARC；≠ LTS／TS／TD climax；≠ Amihud）。
- H1 有淡化鏈樣本（GBP n_is≥106）但 edge 非穩／OOS 衰減；XAU 正 OOS 但 n_is／刀口／is_ratio 未過閘。**唔**改閘／knob。

讀法：機制＝大單成交量份額與滯後有號 mid 回報互相關；≠ LTS 水平高潮、≠ TS 條件均值×r、≠ TD 等待×r、≠ Amihud |r|/V。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。LTS×r 幾何成立但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。下一最短非同構＝**`large-trade-share-abs-return-crosscorr-htf`**（LTS × |r|）。

---

## 3）證據

- `research/evidence/thick_edge_large_trade_share_return_crosscorr_htf_2026_12_10/`
- summary sha256：`36e9b72cf1bf6869dda6e9764b0b909ee775be9e86fba00d5bc98d4a75e3e89f`
- handoff sha256：`84166778819ae544d60f6aa11c23db7d934edd25fcdf1749552ac8deb0775248`
- `lib/a6research/large_trade_share_return_crosscorr_htf_v1.py`／`large_trade_share_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/large-trade-share-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/303 （stack on #302）
- 手交 ts_hk：`2026-12-11 06:57:29`
- PAUSE：`LARGE_TRADE_SHARE_RETURN_CROSSCORR_PAUSE`
