# 百倍所需厚邊搜尋 — impact-term-structure-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 06:23（香港時間 UTC+8）  
Tracker：**AC-372**（父 **AC-131**；上游 ICX×{r,|r|} 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ ICXARC／ICXRC**；**≠ ICX climax**；**≠ ITS climax**；**≠ Amihud**；**≠ IASARC／IASRC**；**≠ PTISARC／PTISRC**；**≠ TIDARC／TIDRC**；**≠ DRARC／DRRC**；**≠ RHARC／RHRC**；**≠ QSARC／QSRC**；**≠ ESRSARC／ESRSRC**；**≠ MRARC／MRRC**；**≠ HSARC／HSRC**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ paused／假槓桿**。ICX×{r,|r|} 格已耗盡。  
※ 族名鎖定 **`impact-term-structure-return-crosscorr-htf`** — 永久衝擊期限結構 |τ|=|mean(π_S−π_L)|（ITS；ITS_WIN=24；H1 Hs=4／Hl=12；H4 Hs=2／Hl=6）與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → ItsrcFade／With／Both。  
期望≠保證。

上游：impact-convexity-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；ICX×{r,|r|} 完）→ 可宣稱維持 PTISRC 疊加 ≈0.2782%/日 → 本層。

---

## 一句

**族 `impact-term-structure-return-crosscorr-htf`（ITSRC：ITSRC_WIN=24；ITS_WIN=24；H1 Hs=4／Hl=12；H4 Hs=2／Hl=6；lag-1 centered cross-corr of ITS |τ| × signed mid r；|ρ|≥CLIMAX_MULT·mean 後淡化 → ItsrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`impact-term-structure-abs-return-crosscorr-htf`（ITS × |r|；≠ ITSRC；≠ ITS／ICX climax；≠ ICXARC／ICXRC；≠ Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×{r,|r|}／MRR×{r,|r|}／ES−RS×{r,|r|}／QS×{r,|r|}／RHL×{r,|r|}／DR×{r,|r|}／TID×{r,|r|}／PTIS×{r,|r|}／IAS×{r,|r|}／ICX×{r,|r|}／假槓桿；≠ ICXARC／ICXRC／ICX climax／ITS climax／IASARC／IASRC／PTISARC／PTISRC／TIDARC／TIDRC／DRARC／DRRC／RHARC／RHRC／QSARC／QSRC／ESRSARC／ESRSRC／MRARC／MRRC／HSARC／HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Amihud／Roll）。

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

失敗標籤：`e_is_nonpos`×19；`e_oos_nonpos`×19；`n_is`×12；`is_ratio`×5；`oos_keep`×5。

近失：XAU H1 Fade／Both — n_is=139（過 n_is 閘）、e_is≈+0.181、e_oos≈−0.103 — 敗 e_oos_nonpos＋oos_keep≈−0.57。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；ITS×r 互相關可合成；≠ ICXRC／ICXARC；≠ ITS climax；≠ Amihud）。
- 實盤 24 格全敗；近失已過 n_is 但 OOS 符號翻轉。**唔**改閘／knob。

讀法：機制＝短／長永久殘餘份額差距與滯後有號 mid 回報互相關；≠ ITS 強度水平高潮、≠ ICX×{r,|r|}、≠ Amihud |r|/V。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。ITS×r 有結構但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。下一最短非同構＝**`impact-term-structure-abs-return-crosscorr-htf`**（ITS × |r|）。

---

## 3）證據

- `research/evidence/thick_edge_impact_term_structure_return_crosscorr_htf_2026_12_10/`
- summary sha256：`286c593960912fcb0b774b4a1d5b7be5b176779d9d066865e7ed4bc196a4ed8a`
- handoff sha256：`05cc4cc4749293b33eba6cb61effc3b1506c077ca9ad1be0f93bf60b3db229da`
- `lib/a6research/impact_term_structure_return_crosscorr_htf_v1.py`／`impact_term_structure_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/impact-term-structure-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/291 （stack on #290）
- 手交 ts_hk：`2026-12-11 06:23:36`
- PAUSE：`IMPACT_TERM_STRUCTURE_RETURN_CROSSCORR_PAUSE`
