# 百倍所需厚邊搜尋 — signed-large-trade-share-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 07:05（香港時間 UTC+8）  
Tracker：**AC-386**（父 **AC-131**；上游 LTSARC 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ LTSARC／LTSRC**；**≠ TSARC／TSRC**；**≠ LTS／SLTS／TS／TD climax**；**≠ TDARC／TDRC**；**≠ Amihud**；**≠ QDARC／QDRC**；**≠ QARARC／QARRC**；**≠ TQRARC／TQRRC**；**≠ ITSARC／ITSRC**；**≠ ICXARC／ICXRC**；**≠ IASARC／IASRC**；**≠ PTISARC／PTISRC**；**≠ TIDARC／TIDRC**；**≠ DRARC／DRRC**；**≠ RHARC／RHRC**；**≠ QSARC／QSRC**；**≠ ESRSARC／ESRSRC**；**≠ MRARC／MRRC**；**≠ HSARC／HSRC**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ paused／假槓桿**。LTS×{r,|r|} 已耗盡。  
※ 族名鎖定 **`signed-large-trade-share-return-crosscorr-htf`** — 有號大單成交量份額 SLTS=sum(sV｜V≥LARGE_K·μ)/sum(V)（SLTS_WIN=24；VOL_FLOOR=1.0；LARGE_K=1.5）與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → SltsrcFade／With／Both。  
期望≠保證。

上游：large-trade-share-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；LTS×{r,|r|} 完）→ 可宣稱維持 PTISRC 疊加 ≈0.2782%/日 → 本層。

---

## 一句

**族 `signed-large-trade-share-return-crosscorr-htf`（SLTSRC：SLTSRC_WIN=24；SLTS_WIN=24；VOL_FLOOR=1.0；LARGE_K=1.5；lag-1 centered cross-corr of SLTS × signed mid r；|ρ|≥CLIMAX_MULT·mean 後淡化 → SltsrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`signed-large-trade-share-abs-return-crosscorr-htf`（SLTS × |r|；≠ SLTSRC；≠ LTSARC／LTSRC；≠ TSARC／TSRC；≠ LTS／SLTS／TS／TD climax；≠ TDARC／TDRC；≠ Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×{r,|r|}／MRR×{r,|r|}／ES−RS×{r,|r|}／QS×{r,|r|}／RHL×{r,|r|}／DR×{r,|r|}／TID×{r,|r|}／PTIS×{r,|r|}／IAS×{r,|r|}／ICX×{r,|r|}／ITS×{r,|r|}／TQR×{r,|r|}／QAR×{r,|r|}／QD×{r,|r|}／TD×{r,|r|}／TS×{r,|r|}／LTS×{r,|r|}／TS／LTS／SLTS climax／假槓桿；≠ LTSARC／LTSRC／TSARC／TSRC／TDARC／TDRC／TD／TS／LTS／SLTS climax／QDARC／QDRC／QARARC／QARRC／TQRARC／TQRRC／ITSARC／ITSRC／ICXARC／ICXRC／IASARC／IASRC／PTISARC／PTISRC／TIDARC／TIDRC／DRARC／DRRC／RHARC／RHRC／QSARC／QSRC／ESRSARC／ESRSRC／MRARC／MRRC／HSARC／HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Amihud／Roll）。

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

失敗標籤：`n_is`×21；`e_is_nonpos`×19；`e_oos_nonpos`×14；`is_ratio`×9；`oos_keep`×2。

近失：`XAUUSD-SLTSRCHTF-H1-SltsrcWith`（n_is=85；e_is≈+0.080；e_oos≈+0.108；is_ratio≈0.734；oos_keep≈1.36）— **僅**樣本牆 n_is＜100；其餘閘已過；**唔**放寬。  
次近：`GBPUSD-SLTSRCHTF-H1-SltsrcWith`（n_is=104；e_is≈−0.118；e_oos≈−0.516）— 有樣本但雙邊 edge 負；**唔**放寬。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；SLTS×r 互相關可合成；≠ LTSRC／LTSARC；≠ TSRC；≠ SLTS／LTS climax；≠ Amihud）。
- XAU With 差 n_is≈15 即過閘；屬樣本牆，**唔**改閘／knob。

讀法：機制＝有號大單成交量份額與滯後有號 mid 回報互相關；≠ LTS 無號份額×r、≠ SLTS 水平高潮、≠ Amihud |r|/V。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。SLTS×r 幾何成立但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。下一最短非同構＝**`signed-large-trade-share-abs-return-crosscorr-htf`**（SLTS × |r|）。

---

## 3）證據

- `research/evidence/thick_edge_signed_large_trade_share_return_crosscorr_htf_2026_12_10/`
- summary sha256：`de4b990b2dcefd685c55118042ed0d54145fc6dc7f62946f23ce7893142a77db`
- handoff sha256：`d2a0efde4e8d359b35bb7950ade9906750addb7179392675482a84b8f2d3842e`
- `lib/a6research/signed_large_trade_share_return_crosscorr_htf_v1.py`／`signed_large_trade_share_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/signed-large-trade-share-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/305 （stack on #304）
- 手交 ts_hk：`2026-12-11 07:04:42`
- PAUSE：`SIGNED_LARGE_TRADE_SHARE_RETURN_CROSSCORR_PAUSE`
