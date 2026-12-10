# 百倍所需厚邊搜尋 — glosten-harris-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 04:50（香港時間 UTC+8）  
Tracker：**AC-349**（父 **AC-131**；上游 glosten-harris-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ GHRC |λ|×r**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ GH climax（S 水平）**；**≠ Amihud／Roll**；**≠ paused／假槓桿**。GH×r 已耗盡。  
※ 族名鎖定 **`glosten-harris-abs-return-crosscorr-htf`** — GH |λ|（OLS r=α+λ·s+ψ·Δq；GH_WIN=24）與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → GharcFade／With／Both。  
期望≠保證。

上游：glosten-harris-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；多 H1 n_is≥100 但邊／OOS 牆）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `glosten-harris-abs-return-crosscorr-htf`（GHARC：GHARC_WIN=24；GH_WIN=24；lag-1 centered cross-corr of GH |λ| × |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → GharcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`hasbrouck-gibbs-return-crosscorr-htf`（Gibbs latent-q×r；≠ GHARC／GHRC／GH climax；≠ PINARC／PINRC；≠ KLRC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／假槓桿；≠ GHRC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／GH climax／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×21；`e_oos_nonpos`×17；`e_is_nonpos`×15；`is_ratio`×7；`oos_keep`×5；`e_is_knife`×2。

近失：XAU H4 GharcFade（n_is=35；e_is≈+0.118；e_oos≈+0.263；n_is＋is_ratio）。最佳 n_is≈114（EUR H1；邊非正）。XAG／XAU H1 近牆（96／93）。

診斷（凍結 knob、唔改閘）：
- **機制有真實 GH |λ|×|r| 互相關＋淡化**（geom 過閘；≠ GHRC／KLARC／PINARC／OFIARC；≠ GH climax S；≠ Amihud）。
- EUR H1 **已過 n_is≥100**，多數格敗喺 n_is／邊。**唔**改閘／knob。PIN＋GH×{r,|r|} 格完。

讀法：機制＝GH 逆向選擇 |λ| 與滯後絕對 mid 回報互相關；≠ GHRC 有號 r、≠ GH 價差 S 水平高潮、≠ Kyle。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。GH |λ|×|r| 有結構但樣本／邊牆。PIN×{r,|r|}＋GH×{r,|r|} 格陣完。下一最短非同構＝**`hasbrouck-gibbs-return-crosscorr-htf`**（Gibbs latent-q×r）。

---

## 3）證據

- `research/evidence/thick_edge_glosten_harris_abs_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/glosten_harris_abs_return_crosscorr_htf_v1.py`／`glosten_harris_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/glosten-harris-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/268（stack on #267）
- 手交 ts_hk：`2026-12-11 04:50:00`
