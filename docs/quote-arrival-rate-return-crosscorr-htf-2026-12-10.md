# 百倍所需厚邊搜尋 — quote-arrival-rate-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 06:35（香港時間 UTC+8）  
Tracker：**AC-376**（父 **AC-131**；上游 TQR×{r,|r|} 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ TQRARC／TQRRC**；**≠ TQR climax**；**≠ QAR climax**；**≠ QARC κ×r**；**≠ QRI×{r,|r|}**；**≠ Amihud**；**≠ ITSARC／ITSRC**；**≠ ICXARC／ICXRC**；**≠ IASARC／IASRC**；**≠ PTISARC／PTISRC**；**≠ TIDARC／TIDRC**；**≠ DRARC／DRRC**；**≠ RHARC／RHRC**；**≠ QSARC／QSRC**；**≠ ESRSARC／ESRSRC**；**≠ MRARC／MRRC**；**≠ HSARC／HSRC**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ paused／假槓桿**。TQR×{r,|r|} 格已耗盡。  
※ 族名鎖定 **`quote-arrival-rate-return-crosscorr-htf`** — 純 mid 修訂 *計數* 到達率 QAR=sum(rev_flag)/W（QAR_WIN=24；REV_FLOOR=1e-5）與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → QarrcFade／With／Both。  
期望≠保證。

上游：trade-quote-ratio-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；TQR×{r,|r|} 完）→ 可宣稱維持 PTISRC 疊加 ≈0.2782%/日 → 本層。

---

## 一句

**族 `quote-arrival-rate-return-crosscorr-htf`（QARRC：QARRC_WIN=24；QAR_WIN=24；REV_FLOOR=1e-5；lag-1 centered cross-corr of QAR × signed mid r；|ρ|≥CLIMAX_MULT·mean 後淡化 → QarrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`quote-arrival-rate-abs-return-crosscorr-htf`（QAR × |r|；≠ QARRC；≠ QAR／TQR climax；≠ QARC；≠ TQRARC／TQRRC；≠ Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×{r,|r|}／MRR×{r,|r|}／ES−RS×{r,|r|}／QS×{r,|r|}／RHL×{r,|r|}／DR×{r,|r|}／TID×{r,|r|}／PTIS×{r,|r|}／IAS×{r,|r|}／ICX×{r,|r|}／ITS×{r,|r|}／TQR×{r,|r|}／QRI×{r,|r|}／QARC／假槓桿；≠ TQRARC／TQRRC／TQR climax／QAR climax／QARC／ITSARC／ITSRC／ICXARC／ICXRC／IASARC／IASRC／PTISARC／PTISRC／TIDARC／TIDRC／DRARC／DRRC／RHARC／RHRC／QSARC／QSRC／ESRSARC／ESRSRC／MRARC／MRRC／HSARC／HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Amihud／Roll）。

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

失敗標籤：`e_oos_nonpos`×21；`n_is`×21；`e_is_nonpos`×19；`oos_keep`×4；`is_ratio`×3。

近失：XAU H1 With — n_is=43、e_is≈+0.112、e_oos≈+0.366 — 敗 **n_is**＜100 ＋ **is_ratio**≈0.306＜0.6。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；QAR×r 互相關可合成；≠ TQRRC／TQRARC；≠ QARC；≠ QAR climax；≠ Amihud）。
- 實盤 24 格全敗；近失 e 符號對但樣本牆＋IS≪OOS。**唔**改閘／knob。

讀法：機制＝純 mid 修訂事件計數到達率與滯後有號 mid 回報互相關；≠ QAR 水平高潮、≠ QARC 二進制 κ×r、≠ TQR 成交／修訂混比×r、≠ Amihud |r|/V。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。QAR×r 有結構但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。下一最短非同構＝**`quote-arrival-rate-abs-return-crosscorr-htf`**（QAR × |r|）。

---

## 3）證據

- `research/evidence/thick_edge_quote_arrival_rate_return_crosscorr_htf_2026_12_10/`
- summary sha256：`06f71253d02d75c7f8197ae9a94376cb8b69ba9f81d14db5f7bbf7139082b9c0`
- handoff sha256：`e2c96055f3cec0833a2d378b870ba717fe7db0c0a8f4eaa115199c6bf2f34f26`
- `lib/a6research/quote_arrival_rate_return_crosscorr_htf_v1.py`／`quote_arrival_rate_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/quote-arrival-rate-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/295 （stack on #294）
- 手交 ts_hk：`2026-12-11 06:35:17`
- PAUSE：`QUOTE_ARRIVAL_RATE_RETURN_CROSSCORR_PAUSE`
