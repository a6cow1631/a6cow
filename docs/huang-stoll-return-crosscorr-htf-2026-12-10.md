# 百倍所需厚邊搜尋 — huang-stoll-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 05:28（香港時間 UTC+8）  
Tracker：**AC-352**（父 **AC-131**；上游 hasbrouck-gibbs-abs-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ Hasbrouck climax**；**≠ HS climax（S 水平）**；**≠ paused／假槓桿**。Gibbs-q×{r,|r|} 格已耗盡。  
※ 族名鎖定 **`huang-stoll-return-crosscorr-htf`** — Huang–Stoll（1997）三路價差 S＝2·(|φ|＋|θ|＋|IH|)（HS_WIN=24）與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → HsrcFade／With／Both。  
期望≠保證。

上游：hasbrouck-gibbs-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；Gibbs-q×{r,|r|} 完）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `huang-stoll-return-crosscorr-htf`（HSRC：HSRC_WIN=24；HS_WIN=24；lag-1 centered cross-corr of HS three-way S × signed mid r；|ρ|≥CLIMAX_MULT·mean 後淡化 → HsrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`huang-stoll-abs-return-crosscorr-htf`（HS S×|r|；≠ HSRC；≠ HS climax；≠ HGARC／HGRC；≠ GHARC／GHRC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／假槓桿；≠ HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Hasbrouck climax／HS climax／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`e_is_nonpos`×21；`e_oos_nonpos`×17；`n_is`×15；`is_ratio`×7；`oos_keep`×3；`e_is_knife`×1。

近失：XAU H1 HsrcWith（n_is=109；e_is≈+0.052；e_oos 非正／oos_keep）。EUR／XAU／XAG H1 **已過 n_is≥100**（110／109／104）但邊／OOS 牆。GBP H1 近牆（97）。

診斷（凍結 knob、唔改閘）：
- **機制有真實 HS 三路 S×r 互相關＋淡化**（geom 過閘；≠ HGRC／HGARC／GHRC／GHARC；≠ HS climax S；≠ Amihud）。
- 多 H1 格過樣本閘，敗喺邊／OOS。**唔**改閘／knob。

讀法：機制＝Huang–Stoll 三路隱含價差與滯後有號 mid 回報互相關；≠ HS 價差 S 水平高潮、≠ GH |λ|、≠ Gibbs latent-q。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。HS S×r 有結構且多格過樣本閘，但邊／OOS 牆。下一最短非同構＝**`huang-stoll-abs-return-crosscorr-htf`**（HS S×|r|）。

---

## 3）證據

- `research/evidence/thick_edge_huang_stoll_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/huang_stoll_return_crosscorr_htf_v1.py`／`huang_stoll_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/huang-stoll-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/271 （stack on #270）
- 手交 ts_hk：`2026-12-11 05:28:09`
