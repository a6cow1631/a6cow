# 百倍所需厚邊搜尋 — trade-size-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 06:54（香港時間 UTC+8）  
Tracker：**AC-383**（父 **AC-131**；上游 TSRC 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ TSRC**；**≠ TDARC／TDRC**；**≠ TD climax**；**≠ TS climax／dispersion／skew／kurtosis**；**≠ QDARC／QDRC**；**≠ Amihud**；**≠ QARARC／QARRC**；**≠ TQRARC／TQRRC**；**≠ ITSARC／ITSRC**；**≠ ICXARC／ICXRC**；**≠ IASARC／IASRC**；**≠ PTISARC／PTISRC**；**≠ TIDARC／TIDRC**；**≠ DRARC／DRRC**；**≠ RHARC／RHRC**；**≠ QSARC／QSRC**；**≠ ESRSARC／ESRSRC**；**≠ MRARC／MRRC**；**≠ HSARC／HSRC**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ paused／假槓桿**。TSRC 已耗盡。  
※ 族名鎖定 **`trade-size-abs-return-crosscorr-htf`** — 條件成交規模 TS=mean(V｜trade-event)（TS_WIN=24；VOL_FLOOR=1.0）與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → TsarcFade／With／Both。  
期望≠保證。

上游：trade-size-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；TS×r 完）→ 可宣稱維持 PTISRC 疊加 ≈0.2782%/日 → 本層。

---

## 一句

**族 `trade-size-abs-return-crosscorr-htf`（TSARC：TSARC_WIN=24；TS_WIN=24；VOL_FLOOR=1.0；lag-1 centered cross-corr of TS × abs mid |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → TsarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`large-trade-share-return-crosscorr-htf`（LTS × r；≠ TSARC；≠ TSRC；≠ LTS／TS／TD climax；≠ TDARC／TDRC；≠ Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×{r,|r|}／MRR×{r,|r|}／ES−RS×{r,|r|}／QS×{r,|r|}／RHL×{r,|r|}／DR×{r,|r|}／TID×{r,|r|}／PTIS×{r,|r|}／IAS×{r,|r|}／ICX×{r,|r|}／ITS×{r,|r|}／TQR×{r,|r|}／QAR×{r,|r|}／QD×{r,|r|}／TD×{r,|r|}／TS×r／TS climax／TSD／TSS／TSK／QRI×{r,|r|}／假槓桿；≠ TSRC／TDARC／TDRC／TD climax／TS climax／TSD／TSS／TSK／QDARC／QDRC／QARARC／QARRC／TQRARC／TQRRC／ITSARC／ITSRC／ICXARC／ICXRC／IASARC／IASRC／PTISARC／PTISRC／TIDARC／TIDRC／DRARC／DRRC／RHARC／RHRC／QSARC／QSRC／ESRSARC／ESRSRC／MRARC／MRRC／HSARC／HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Amihud／Roll）。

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

失敗標籤：`e_oos_nonpos`×17；`e_is_nonpos`×15；`n_is`×12；`oos_keep`×9；`is_ratio`×7。

近失：`GBPUSD-TSARCHTF-H1-TsarcFade`（n_is=111；e_is≈+0.093；e_oos≈−0.140；oos_keep≈−1.51）— IS 正但 OOS 翻負；**唔**放寬。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；TS×|r| 互相關可合成；≠ TSRC；≠ TDRC／TDARC；≠ TS／TD climax；≠ Amihud）。
- H1 有淡化鏈樣本（n_is≥104）但 edge 非穩／OOS 衰減。**唔**改閘／knob。

讀法：機制＝條件成交規模與滯後絕對 mid 回報互相關；≠ TSRC（有號 r）、≠ TS 水平高潮、≠ TD 等待×|r|、≠ Amihud |r|/V。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。TS×|r| 幾何成立但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。下一最短非同構＝**`large-trade-share-return-crosscorr-htf`**（LTS × r）。

---

## 3）證據

- `research/evidence/thick_edge_trade_size_abs_return_crosscorr_htf_2026_12_10/`
- summary sha256：`96b75df31e17a0068bb683b613bec4c1005dc55a6d080c33b306b5cd5d7bbcfd`
- handoff sha256：`2107dde42f1f411c4022b100112d2bb7d14a938e3de21284f289ada6e3fda05f`
- `lib/a6research/trade_size_abs_return_crosscorr_htf_v1.py`／`trade_size_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/trade-size-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/302 （stack on #301）
- 手交 ts_hk：`2026-12-11 06:53:58`
- PAUSE：`TRADE_SIZE_ABS_RETURN_CROSSCORR_PAUSE`
