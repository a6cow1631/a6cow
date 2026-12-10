# 百倍所需厚邊搜尋 — perm-temp-impact-share-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 06:06（香港時間 UTC+8）  
Tracker：**AC-366**（父 **AC-131**；上游 TID×{r,|r|} 格耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ TIDARC／TIDRC**；**≠ TID climax**；**≠ PTIS climax**；**≠ DRARC／DRRC**；**≠ RHARC／RHRC**；**≠ Amihud**；**≠ QSARC／QSRC**；**≠ ESRSARC／ESRSRC**；**≠ MRARC／MRRC**；**≠ HSARC／HSRC**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ paused／假槓桿**。TID×{r,|r|} 已耗盡（TIDARC 1／24 疊加略稀）。  
※ 族名鎖定 **`perm-temp-impact-share-return-crosscorr-htf`** — 永久／臨時衝擊份額 PTIS（PTIS_WIN=24；H1 PERM_H=12／H4=6）與 signed mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → PtisrcFade／With／Both。  
期望≠保證。

上游：temp-impact-decay-abs-return-crosscorr-htf PASS_BELOW_0P61（1／24；TID×{r,|r|} 完；疊加略稀）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `perm-temp-impact-share-return-crosscorr-htf`（PTISRC：PTISRC_WIN=24；PTIS_WIN=24；H1 M=12／H4 M=6；lag-1 centered cross-corr of PTIS × signed mid r；|ρ|≥CLIMAX_MULT·mean 後淡化 → PtisrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 2／24。袖疊加 session_order OOS≈0.2782%/日（ortho base≈0.2565%；抬升 +0.0217pp；准入 2；solo≈0.0494%）。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`PASS_BELOW_0P61`。※ 下一＝`perm-temp-impact-share-abs-return-crosscorr-htf`（PTIS×|r|；≠ PTISRC；≠ PTIS climax；≠ TIDARC／TIDRC；≠ Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×{r,|r|}／MRR×{r,|r|}／ES−RS×{r,|r|}／QS×{r,|r|}／RHL×{r,|r|}／DR×{r,|r|}／TID×{r,|r|}／假槓桿；≠ TIDARC／TIDRC／TID climax／PTIS climax／DRARC／DRRC／RHARC／RHRC／QSARC／QSRC／ESRSARC／ESRSRC／MRARC／MRRC／HSARC／HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **2** |
| 袖疊加主測 | **≈0.2782%/日**（相對 ortho base 抬升 **+0.0217pp**） |
| 最佳 solo 過閘 | **≈0.0494%/日**（XAU H1 PtisrcFade／Both） |
| 相對 0.61% | **差 ≈2.20×** |

過閘線（同源）：
- `XAUUSD-PTISRCHTF-H1-PtisrcFade-L24-F6-W24-I24-M12-TS48`
- `XAUUSD-PTISRCHTF-H1-PtisrcBoth-L24-F6-W24-I24-M12-TS48`

（n_is=144；e_is≈+0.117；e_oos≈+0.132；is_ratio≈0.889；oos_keep≈1.13）

失敗標籤：`e_oos_nonpos`×18；`e_is_nonpos`×16；`n_is`×12；`oos_keep`×3；`is_ratio`×1；`e_is_knife`×1。

近失：XAU H4 Fade／Both／With 邊／OOS 正但 **僅敗 n_is=37＜100**。

診斷（凍結 knob、唔改閘）：
- **機制有真實 PTIS×r 互相關＋淡化**（geom 過閘；2 線過 IS-stable；疊加有正抬升；≠ PTIS climax；≠ TIDARC／TIDRC；≠ Amihud）。
- 疊加抬至 ≈0.2782%/日，仍≪0.61%。**唔**改閘／knob。

讀法：機制＝永久／臨時衝擊份額與滯後 signed mid 回報互相關；≠ PTIS 強度水平高潮、≠ TID×{r,|r|}、≠ Amihud |r|/V。

---

## 2）判定

**`PASS_BELOW_0P61`**。PTIS×r 有結構、2 線過閘、疊加抬升 +0.0217pp，但仍距 0.61% ≈2.20×。下一最短非同構＝**`perm-temp-impact-share-abs-return-crosscorr-htf`**（PTIS×|r|）。

---

## 3）證據

- `research/evidence/thick_edge_perm_temp_impact_share_return_crosscorr_htf_2026_12_10/`
- summary sha256：`9f0fd908e63e4839ddda0f9f293892e80e7cd6219b4ad60c6853e740a8918dbe`
- handoff sha256：`1183e2f8683b6d38cc5e7a6f7e617da809346a82e91df71a3695c43d7442aeda`
- `lib/a6research/perm_temp_impact_share_return_crosscorr_htf_v1.py`／`perm_temp_impact_share_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/perm-temp-impact-share-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/285 （stack on #284）
- 手交 ts_hk：`2026-12-11 06:06:29`
