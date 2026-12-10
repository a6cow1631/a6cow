# 百倍所需厚邊搜尋 — trade-size-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 06:52（香港時間 UTC+8）  
Tracker：**AC-382**（父 **AC-131**；上游 TD×{r,|r|} 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ TDARC／TDRC**；**≠ TD climax**；**≠ trade-size climax／dispersion／skew／kurtosis**；**≠ QDARC／QDRC**；**≠ Amihud**；**≠ QARARC／QARRC**；**≠ TQRARC／TQRRC**；**≠ ITSARC／ITSRC**；**≠ ICXARC／ICXRC**；**≠ IASARC／IASRC**；**≠ PTISARC／PTISRC**；**≠ TIDARC／TIDRC**；**≠ DRARC／DRRC**；**≠ RHARC／RHRC**；**≠ QSARC／QSRC**；**≠ ESRSARC／ESRSRC**；**≠ MRARC／MRRC**；**≠ HSARC／HSRC**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ paused／假槓桿**。TD×{r,|r|} 格已耗盡。  
※ 族名鎖定 **`trade-size-return-crosscorr-htf`** — 條件成交規模 TS=mean(V｜trade-event)（TS_WIN=24；VOL_FLOOR=1.0）與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → TsrcFade／With／Both。  
期望≠保證。

上游：trade-duration-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；TD×{r,|r|} 完）→ 可宣稱維持 PTISRC 疊加 ≈0.2782%/日 → 本層。

---

## 一句

**族 `trade-size-return-crosscorr-htf`（TSRC：TSRC_WIN=24；TS_WIN=24；VOL_FLOOR=1.0；lag-1 centered cross-corr of TS × signed mid r；|ρ|≥CLIMAX_MULT·mean 後淡化 → TsrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`trade-size-abs-return-crosscorr-htf`（mean(V|trade) × |r|；≠ TSRC；≠ TDARC／TDRC；≠ TD／TS climax；≠ QDARC／QDRC；≠ Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×{r,|r|}／MRR×{r,|r|}／ES−RS×{r,|r|}／QS×{r,|r|}／RHL×{r,|r|}／DR×{r,|r|}／TID×{r,|r|}／PTIS×{r,|r|}／IAS×{r,|r|}／ICX×{r,|r|}／ITS×{r,|r|}／TQR×{r,|r|}／QAR×{r,|r|}／QD×{r,|r|}／TD×{r,|r|}／TS climax／TSD／TSS／TSK／QRI×{r,|r|}／假槓桿；≠ TDARC／TDRC／TD climax／TS climax／TSD／TSS／TSK／QDARC／QDRC／QARARC／QARRC／TQRARC／TQRRC／ITSARC／ITSRC／ICXARC／ICXRC／IASARC／IASRC／PTISARC／PTISRC／TIDARC／TIDRC／DRARC／DRRC／RHARC／RHRC／QSARC／QSRC／ESRSARC／ESRSRC／MRARC／MRRC／HSARC／HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Amihud／Roll）。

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

失敗標籤：`e_is_nonpos`×19；`e_oos_nonpos`×19；`n_is`×12；`is_ratio`×5；`oos_keep`×4；`e_is_knife`×2。

近失：`XAUUSD-TSRCHTF-H1-TsrcWith`（n_is=130；e_is≈+0.073；e_oos≈+0.147；is_ratio≈0.499＜0.6）— 僅差 is_ratio 閘；**唔**放寬。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；TS×r 互相關可合成；≠ TDRC／TDARC；≠ TS／TD climax；≠ Amihud）。
- 有淡化鏈樣本（H1 n_is≥130）但 edge 非穩／is_ratio 或 e≤0。**唔**改閘／knob。

讀法：機制＝條件成交規模與滯後有號 mid 回報互相關；≠ TS 水平高潮、≠ TD 等待×r、≠ Amihud |r|/V。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。TS×r 幾何成立但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。下一最短非同構＝**`trade-size-abs-return-crosscorr-htf`**（mean(V|trade) × |r|）。

---

## 3）證據

- `research/evidence/thick_edge_trade_size_return_crosscorr_htf_2026_12_10/`
- summary sha256：`711921ec90b7501cd88df5ce3e936545b751b8f3d6497d287f91dd4b48c31cbe`
- handoff sha256：`9902d74638a07a132fd8c4bd33f833425b54683decc98c39f156168945b43290`
- `lib/a6research/trade_size_return_crosscorr_htf_v1.py`／`trade_size_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/trade-size-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/301 （stack on #300）
- 手交 ts_hk：`2026-12-11 06:51:20`
- PAUSE：`TRADE_SIZE_RETURN_CROSSCORR_PAUSE`
