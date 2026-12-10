# 百倍所需厚邊搜尋 — huang-stoll-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 05:31（香港時間 UTC+8）  
Tracker：**AC-353**（父 **AC-131**；上游 huang-stoll-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ HSRC（S×r）**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ Hasbrouck climax**；**≠ HS climax（S 水平）**；**≠ paused／假槓桿**。HSRC 已耗盡。  
※ 族名鎖定 **`huang-stoll-abs-return-crosscorr-htf`** — Huang–Stoll（1997）三路價差 S＝2·(|φ|＋|θ|＋|IH|)（HS_WIN=24）與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → HsarcFade／With／Both。  
期望≠保證。

上游：huang-stoll-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；HS×r 完）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `huang-stoll-abs-return-crosscorr-htf`（HSARC：HSARC_WIN=24；HS_WIN=24；lag-1 centered cross-corr of HS three-way S × |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → HsarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 2／24。袖疊加 session_order OOS≈0.2328%/日（抬升 −0.0238pp vs base≈0.2565% → **負抬升，唔抬宣稱**）。可宣稱維持 ≈0.2565%/日。距 0.61% ≈ **2.38×**（stack 自身距 ≈2.62×）。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`PASS_BELOW_0P61`。※ HS×{r,|r|} 格陣完。下一＝`mrr-return-crosscorr-htf`（MRR λ×r；≠ HSARC／HSRC；≠ HS climax；≠ HGARC／HGRC；≠ GHARC／GHRC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×r／假槓桿；≠ HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／Hasbrouck climax／HS climax／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **2** |
| 准入疊加 | **2**（XAU H1 HsarcFade／Both） |
| 袖疊加 session_order OOS | ≈**0.2328%/日**（抬升 −0.0238pp） |
| 可宣稱主測 | **0.2565%/日**（負抬升 → 維持 base；抬升 0） |
| 相對 0.61% | **差 ≈2.38×**（claimable）；stack 自身 ≈2.62× |
| 最佳 solo OOS | ≈0.0447%/日 |
| eqw／naive_ub | ≈0.0607%／≈0.6194%（naive 唔作宣稱） |

失敗標籤：`e_is_nonpos`×19；`n_is`×18；`e_oos_nonpos`×14；`is_ratio`×8；`oos_keep`×3。

過閘格：XAU H1 HsarcFade（n_is=104；e_is≈+0.167；e_oos≈+0.147；oos_keep≈0.88）；XAU H1 HsarcBoth（同族准入）。

診斷（凍結 knob、唔改閘）：
- **機制有真實 HS 三路 S×|r| 互相關＋淡化**（geom 過閘；≠ HSRC／HGARC／HGRC／GHRC／GHARC；≠ HS climax S；≠ Amihud）。
- 2 格過 IS-stable，但疊加相對 ortho+AR base **負抬升** → 唔抬可宣稱。**唔**改閘／knob。HS×{r,|r|} 格陣完。

讀法：機制＝Huang–Stoll 三路隱含價差與滯後絕對 mid 回報互相關；≠ HSRC 有號 r、≠ HS 價差 S 水平高潮、≠ GH |λ|、≠ Gibbs latent-q。

---

## 2）判定

**`PASS_BELOW_0P61`**（未達 0.61%；負抬升）。HS S×|r| 有結構且 XAU H1 過閘，但疊加唔抬宣稱。HS×{r,|r|} 格陣完。下一最短非同構＝**`mrr-return-crosscorr-htf`**（Madhavan–Richardson–Roomans λ×r）。

---

## 3）證據

- `research/evidence/thick_edge_huang_stoll_abs_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/huang_stoll_abs_return_crosscorr_htf_v1.py`／`huang_stoll_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/huang-stoll-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/272 （stack on #271）
- 手交 ts_hk：`2026-12-11 05:31:20`
