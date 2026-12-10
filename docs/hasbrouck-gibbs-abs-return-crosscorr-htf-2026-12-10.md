# 百倍所需厚邊搜尋 — hasbrouck-gibbs-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 05:24（香港時間 UTC+8）  
Tracker：**AC-351**（父 **AC-131**；上游 hasbrouck-gibbs-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ HGRC（q×r）**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ Hasbrouck climax（S=2E[|c|] 水平）**；**≠ paused／假槓桿**。HGRC 已耗盡。  
※ 族名鎖定 **`hasbrouck-gibbs-abs-return-crosscorr-htf`** — Hasbrouck (2009) Gibbs 後驗末端潛在 q（E[q_T]；GIBBS_WIN=24；N_SWEEPS=24／BURN=8）與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → HgarcFade／With／Both。  
期望≠保證。

上游：hasbrouck-gibbs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；Gibbs-q×r 完）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `hasbrouck-gibbs-abs-return-crosscorr-htf`（HGARC：HGARC_WIN=24；GIBBS_WIN=24；lag-1 centered cross-corr of Gibbs latent E[q_T] × |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → HgarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`huang-stoll-return-crosscorr-htf`（Huang–Stoll 三路價差×r；≠ HGARC／HGRC；≠ Hasbrouck climax；≠ GHARC／GHRC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×r／假槓桿；≠ HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Hasbrouck climax／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×14；`e_oos_nonpos`×14；`is_ratio`×6；`oos_keep`×6。

近失：EUR H1 HgarcFade／Both（n_is=79；e_is≈+0.155；e_oos≈+0.109；僅 n_is）。GBP H4 Fade／Both（n_is=15；雙正邊）。最佳 n_is≈82（XAG H1）。

診斷（凍結 knob、唔改閘）：
- **機制有真實 Gibbs latent-q×|r| 互相關＋淡化**（geom 過閘；≠ HGRC／GHARC／GHRC／PINARC；≠ Hasbrouck climax S；≠ Amihud）。
- **無格過 n_is≥100**；EUR H1 近牆且雙正邊。**唔**改閘／knob。GH×{r,|r|}＋Gibbs-q×{r,|r|} 格陣完。

讀法：機制＝Hasbrouck Gibbs 潛在交易方向 E[q_T] 與滯後絕對 mid 回報互相關；≠ HGRC 有號 r、≠ Hasbrouck 價差 S 水平高潮、≠ GH |λ|。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。Gibbs latent-q×|r| 有結構但樣本／邊牆。GH＋Hasbrouck-Gibbs 互相關格陣完。下一最短非同構＝**`huang-stoll-return-crosscorr-htf`**（Huang–Stoll 三路價差×r）。

---

## 3）證據

- `research/evidence/thick_edge_hasbrouck_gibbs_abs_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/hasbrouck_gibbs_abs_return_crosscorr_htf_v1.py`／`hasbrouck_gibbs_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/hasbrouck-gibbs-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/270（stack on #269）
- 手交 ts_hk：`2026-12-11 05:24:44`
