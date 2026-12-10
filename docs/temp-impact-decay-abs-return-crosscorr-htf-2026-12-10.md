# 百倍所需厚邊搜尋 — temp-impact-decay-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 06:03（香港時間 UTC+8）  
Tracker：**AC-365**（父 **AC-131**；上游 TID×r 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ TIDRC**；**≠ TID climax**；**≠ DRARC／DRRC**；**≠ RHARC／RHRC**；**≠ Amihud**；**≠ QSARC／QSRC**；**≠ ESRSARC／ESRSRC**；**≠ MRARC／MRRC**；**≠ HSARC／HSRC**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ paused／假槓桿**。TIDRC 已耗盡。  
※ 族名鎖定 **`temp-impact-decay-abs-return-crosscorr-htf`** — 臨時 mid 位移衰減 TID（TID_WIN=24；H1 TID_MAX=12／H4=6）與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → TidarcFade／With／Both。  
期望≠保證。

上游：temp-impact-decay-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；TID×r 完）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `temp-impact-decay-abs-return-crosscorr-htf`（TIDARC：TIDARC_WIN=24；TID_WIN=24；H1 M=12／H4 M=6；lag-1 centered cross-corr of TID × abs mid |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → TidarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 1／24。袖疊加 session_order OOS≈0.2555%/日（ortho base≈0.2565%；抬升 −0.0010pp；准入 1；solo≈0.0643%）。距 0.61% ≈ **2.39×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`PASS_BELOW_0P61`。TID×{r,|r|} 格完。※ 下一＝`perm-temp-impact-share-return-crosscorr-htf`（永久／臨時衝擊份額 × r；≠ TIDARC／TIDRC；≠ TID／PTIS climax；≠ Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×{r,|r|}／MRR×{r,|r|}／ES−RS×{r,|r|}／QS×{r,|r|}／RHL×{r,|r|}／DR×{r,|r|}／TID×r／假槓桿；≠ TIDRC／TID climax／DRARC／DRRC／DR climax／RHARC／RHRC／QSARC／QSRC／ESRSARC／ESRSRC／MRARC／MRRC／HSARC／HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **1** |
| 袖疊加主測 | **≈0.2555%/日**（相對 ortho base 抬升 −0.0010pp） |
| 最佳 solo 過閘 | **≈0.0643%/日**（XAU H1 TidarcWith） |
| 相對 0.61% | **差 ≈2.39×** |

過閘線：`XAUUSD-TIDARCHTF-H1-TidarcWith-L24-F6-W24-I24-M12-TS48` — n_is=121；e_is≈+0.260；e_oos≈+0.169；is_ratio≈1.54；oos_keep≈0.65。

失敗標籤：`e_oos_nonpos`×16；`e_is_nonpos`×15；`n_is`×12；`oos_keep`×8；`is_ratio`×5；`e_is_knife`×2。

近失：XAU H4 Fade／Both e_is≈+0.469、e_oos≈+0.071 — 敗 n_is=38＋oos_keep=0.152；XAG H1 Fade／Both e_is≈+0.118 但 e_oos 負。

診斷（凍結 knob、唔改閘）：
- **機制有真實 TID×|r| 互相關＋淡化**（geom 過閘；1 線過 IS-stable；≠ TIDRC；≠ TID climax；≠ DRARC；≠ Amihud）。
- 疊加准入後主測略低於 ortho base（負抬升）；solo≪0.61%。**唔**改閘／knob。

讀法：機制＝臨時 mid 位移衰減與滯後絕對 mid 回報互相關；≠ TID×r、≠ TID 強度水平高潮、≠ DR×{r,|r|}、≠ Amihud |r|/V。

---

## 2）判定

**`PASS_BELOW_0P61`**。TID×|r| 有結構且 1 線過閘，但疊加仍≈0.2555%/日、距 0.61% ≈2.39×。TID×{r,|r|} 格陣完。下一最短非同構＝**`perm-temp-impact-share-return-crosscorr-htf`**（永久／臨時衝擊份額 × r）。

---

## 3）證據

- `research/evidence/thick_edge_temp_impact_decay_abs_return_crosscorr_htf_2026_12_10/`
- summary sha256：`4184ad7d3a85ed9922e7bd9946716eb106d134cc50703c85859a5ada4bcce512`
- handoff sha256：`78c7bf105d82137b7fe0974b9019d1d91d2133bdfab491d1c01b0f1b56ff9a57`
- `lib/a6research/temp_impact_decay_abs_return_crosscorr_htf_v1.py`／`temp_impact_decay_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/temp-impact-decay-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/284 （stack on #283）
- 手交 ts_hk：`2026-12-11 06:03:57`
