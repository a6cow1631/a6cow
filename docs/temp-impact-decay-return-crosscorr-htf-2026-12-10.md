# 百倍所需厚邊搜尋 — temp-impact-decay-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 06:01（香港時間 UTC+8）  
Tracker：**AC-364**（父 **AC-131**；上游 DR×{r,|r|} 格耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ DRARC／DRRC**；**≠ DR climax**；**≠ TID climax**；**≠ RHARC／RHRC**；**≠ Amihud**；**≠ QSARC／QSRC**；**≠ ESRSARC／ESRSRC**；**≠ MRARC／MRRC**；**≠ HSARC／HSRC**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ paused／假槓桿**。DR×{r,|r|} 已耗盡。  
※ 族名鎖定 **`temp-impact-decay-return-crosscorr-htf`** — 臨時 mid 位移衰減 TID（TID_WIN=24；H1 TID_MAX=12／H4=6）與 signed mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → TidrcFade／With／Both。  
期望≠保證。

上游：depth-replenishment-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；DR×{r,|r|} 完）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `temp-impact-decay-return-crosscorr-htf`（TIDRC：TIDRC_WIN=24；TID_WIN=24；H1 M=12／H4 M=6；lag-1 centered cross-corr of TID × signed mid r；|ρ|≥CLIMAX_MULT·mean 後淡化 → TidrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`temp-impact-decay-abs-return-crosscorr-htf`（TID×|r|；≠ TIDRC；≠ TID climax；≠ DRARC／DRRC；≠ Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×{r,|r|}／MRR×{r,|r|}／ES−RS×{r,|r|}／QS×{r,|r|}／RHL×{r,|r|}／DR×{r,|r|}／假槓桿；≠ DRARC／DRRC／DR climax／TID climax／RHARC／RHRC／QSARC／QSRC／ESRSARC／ESRSRC／MRARC／MRRC／HSARC／HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`e_is_nonpos`×21；`e_oos_nonpos`×18；`n_is`×12；`is_ratio`×6；`oos_keep`×2。

近失：全部 H1 **已過 n_is≥100**（EUR 115／GBP 121／XAU 136／XAG 126）但 e_is 全非正；**XAU H4 With** e_is≈+0.056、e_oos≈+0.507、oos_keep≈9.08 — **敗 n_is=37＜100 ＋ is_ratio=0.110＜0.6**；XAU H4 Fade／Both e_is≈+0.353 但 e_oos 負＋n_is=37。

診斷（凍結 knob、唔改閘）：
- **機制有真實 TID×r 互相關＋淡化**（geom 過閘；≠ TID climax；≠ DRARC／DRRC；≠ Amihud）。
- 全 H1 過樣本閘；近失敗喺邊／is_ratio／H4 樣本。**唔**改閘／knob。

讀法：機制＝臨時 mid 位移衰減與滯後 signed mid 回報互相關；≠ TID 強度水平高潮、≠ DR×{r,|r|}、≠ Amihud |r|/V。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。TID×r 有結構且全 H1 過樣本閘，但邊／OOS／is_ratio 牆。下一最短非同構＝**`temp-impact-decay-abs-return-crosscorr-htf`**（TID×|r|）。

---

## 3）證據

- `research/evidence/thick_edge_temp_impact_decay_return_crosscorr_htf_2026_12_10/`
- summary sha256：`4d4a42ef192dcacbd6174f6f65c6c67443bd225f9128e38b470e8b4943d5c247`
- handoff sha256：`15247f4d5466dc64fe7712557ac51a32924fb522f3fcbaddfc287203a20bfc49`
- `lib/a6research/temp_impact_decay_return_crosscorr_htf_v1.py`／`temp_impact_decay_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/temp-impact-decay-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/283 （stack on #282）
- 手交 ts_hk：`2026-12-11 06:01:14`
