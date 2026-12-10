# 百倍所需厚邊搜尋 — trade-quote-ratio-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 06:28（香港時間 UTC+8）  
Tracker：**AC-374**（父 **AC-131**；上游 ITS×{r,|r|}／衝擊份額幾何格耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ ITSARC／ITSRC**；**≠ ITS climax**；**≠ QRI climax**；**≠ QRI×{r,|r|}**；**≠ Amihud**；**≠ ICXARC／ICXRC**；**≠ IASARC／IASRC**；**≠ PTISARC／PTISRC**；**≠ TIDARC／TIDRC**；**≠ DRARC／DRRC**；**≠ RHARC／RHRC**；**≠ QSARC／QSRC**；**≠ ESRSARC／ESRSRC**；**≠ MRARC／MRRC**；**≠ HSARC／HSRC**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ paused／假槓桿**。ITS×{r,|r|} 同衝擊份額幾何格已耗盡。  
※ 族名鎖定 **`trade-quote-ratio-return-crosscorr-htf`** — Hasbrouck 式成交／報價修訂活動比 TQR=sum(V)/max(n_rev,ε)（TQR_WIN=24；REV_FLOOR=1e-5）與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → TqrrcFade／With／Both。  
期望≠保證。

上游：impact-term-structure-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；ITS×{r,|r|} 完）→ 可宣稱維持 PTISRC 疊加 ≈0.2782%/日 → 本層。

---

## 一句

**族 `trade-quote-ratio-return-crosscorr-htf`（TQRRC：TQRRC_WIN=24；TQR_WIN=24；REV_FLOOR=1e-5；lag-1 centered cross-corr of TQR × signed mid r；|ρ|≥CLIMAX_MULT·mean 後淡化 → TqrrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`trade-quote-ratio-abs-return-crosscorr-htf`（TQR × |r|；≠ TQRRC；≠ TQR／QRI climax；≠ ITSARC／ITSRC；≠ QRI×{r,|r|}；≠ Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×{r,|r|}／MRR×{r,|r|}／ES−RS×{r,|r|}／QS×{r,|r|}／RHL×{r,|r|}／DR×{r,|r|}／TID×{r,|r|}／PTIS×{r,|r|}／IAS×{r,|r|}／ICX×{r,|r|}／ITS×{r,|r|}／QRI×{r,|r|}／假槓桿；≠ ITSARC／ITSRC／ITS climax／QRI climax／ICXARC／ICXRC／IASARC／IASRC／PTISARC／PTISRC／TIDARC／TIDRC／DRARC／DRRC／RHARC／RHRC／QSARC／QSRC／ESRSARC／ESRSRC／MRARC／MRRC／HSARC／HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Amihud／Roll）。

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

失敗標籤：`e_is_nonpos`×19；`e_oos_nonpos`×18；`n_is`×12；`is_ratio`×5；`oos_keep`×5。

近失：XAU H1 With — n_is=132、e_is≈+0.159、e_oos≈+0.075 — 敗 **僅** oos_keep≈0.469＜0.5。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；TQR×r 互相關可合成；≠ ITSRC／ITSARC；≠ TQR climax；≠ Amihud）。
- 實盤 24 格全敗；近失已過 n_is／e 符號但 OOS 衰減。**唔**改閘／knob。

讀法：機制＝成交量相對 mid 修訂事件數活動比與滯後有號 mid 回報互相關；≠ TQR 強度水平高潮、≠ QRI |Δmid|/mid 尺寸、≠ ITS×r、≠ Amihud |r|/V。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。TQR×r 有結構但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。下一最短非同構＝**`trade-quote-ratio-abs-return-crosscorr-htf`**（TQR × |r|）。

---

## 3）證據

- `research/evidence/thick_edge_trade_quote_ratio_return_crosscorr_htf_2026_12_10/`
- summary sha256：`bd218625d19d2d8f5f60b222c21721d7aa47fd371fdab685eef476f47cc038d2`
- handoff sha256：`56f4afccd30cae06c3c0a4ab9810fd012a97645fb215596758c66222d758bce1`
- `lib/a6research/trade_quote_ratio_return_crosscorr_htf_v1.py`／`trade_quote_ratio_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/trade-quote-ratio-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/293 （stack on #292）
- 手交 ts_hk：`2026-12-11 06:28:43`
- PAUSE：`TRADE_QUOTE_RATIO_RETURN_CROSSCORR_PAUSE`
