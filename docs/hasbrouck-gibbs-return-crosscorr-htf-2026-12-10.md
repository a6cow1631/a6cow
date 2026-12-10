# 百倍所需厚邊搜尋 — hasbrouck-gibbs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 04:59（香港時間 UTC+8）  
Tracker：**AC-350**（父 **AC-131**；上游 glosten-harris-abs-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ Hasbrouck climax（S=2E[|c|] 水平）**；**≠ paused／假槓桿**。GH×{r,|r|} 格已耗盡。  
※ 族名鎖定 **`hasbrouck-gibbs-return-crosscorr-htf`** — Hasbrouck (2009) Gibbs 後驗末端潛在 q（E[q_T]；GIBBS_WIN=24；N_SWEEPS=24／BURN=8）與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → HgrcFade／With／Both。  
期望≠保證。

上游：glosten-harris-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；GH×{r,|r|} 完）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `hasbrouck-gibbs-return-crosscorr-htf`（HGRC：HGRC_WIN=24；GIBBS_WIN=24；lag-1 centered cross-corr of Gibbs latent E[q_T] × signed mid r；|ρ|≥CLIMAX_MULT·mean 後淡化 → HgrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`hasbrouck-gibbs-abs-return-crosscorr-htf`（Gibbs latent-q×|r|；≠ HGRC；≠ Hasbrouck climax；≠ GHARC／GHRC；≠ PINARC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／假槓桿；≠ GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Hasbrouck climax／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×20；`e_oos_nonpos`×20；`is_ratio`×2；`oos_keep`×1。

近失：XAU H4 HgrcFade／Both（n_is=12；e_is≈+0.415；e_oos≈+0.338；僅 n_is）。最佳 n_is≈88（XAG H1；邊非正）。XAU／GBP／EUR H1 近牆（85／83／78）。

診斷（凍結 knob、唔改閘）：
- **機制有真實 Gibbs latent-q×r 互相關＋淡化**（geom 過閘；≠ GHRC／GHARC／PINRC／TSRC；≠ Hasbrouck climax S；≠ Amihud）。
- **無格過 n_is≥100**；多數格敗喺 n_is／邊。**唔**改閘／knob。GH×{r,|r|}＋Gibbs-q×r 格完一半；下一補 |r|。

讀法：機制＝Hasbrouck Gibbs 潛在交易方向 E[q_T] 與滯後有號 mid 回報互相關；≠ Hasbrouck 價差 S 水平高潮、≠ GH |λ|、≠ PIN。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。Gibbs latent-q×r 有結構但樣本／邊牆。下一最短非同構＝**`hasbrouck-gibbs-abs-return-crosscorr-htf`**（Gibbs latent-q×|r|）。

---

## 3）證據

- `research/evidence/thick_edge_hasbrouck_gibbs_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/hasbrouck_gibbs_return_crosscorr_htf_v1.py`／`hasbrouck_gibbs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/hasbrouck-gibbs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/269（stack on #268）
- 手交 ts_hk：`2026-12-11 04:59:05`
