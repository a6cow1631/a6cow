# 百倍所需厚邊搜尋 — mrr-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 05:36（香港時間 UTC+8）  
Tracker：**AC-355**（父 **AC-131**；上游 mrr-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ MRRC（|λ|×r）**；**≠ HSARC／HSRC**；**≠ HGARC／HGRC**；**≠ GHRC／GHARC**；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ MRR climax（|λ| 水平）**；**≠ Hasbrouck climax**；**≠ HS climax**；**≠ paused／假槓桿**。MRRC 已耗盡。  
※ 族名鎖定 **`mrr-abs-return-crosscorr-htf`** — Madhavan–Richardson–Roomans（1997）|λ|（β1=λ＋φ，β2=−(λρ＋φ)；MRR_WIN=24）與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → MrarcFade／With／Both。  
期望≠保證。

上游：mrr-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；MRR×r 完）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `mrr-abs-return-crosscorr-htf`（MRARC：MRARC_WIN=24；MRR_WIN=24；lag-1 centered cross-corr of MRR |λ| × |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → MrarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ MRR×{r,|r|} 格陣完。下一＝`espread-rspread-return-crosscorr-htf`（(ES−RS)×r；≠ MRARC／MRRC；≠ MRR climax；≠ HSARC／HSRC；≠ GHARC／GHRC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／GH×{r,|r|}／Gibbs-q×{r,|r|}／HS×{r,|r|}／MRR×r／假槓桿；≠ MRRC／HSARC／HSRC／HGARC／HGRC／GHRC／GHARC／PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／MRR climax／Hasbrouck climax／HS climax／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`e_is_nonpos`×19；`n_is`×18；`e_oos_nonpos`×16；`is_ratio`×6；`oos_keep`×3。

近失：XAU H4 MrarcFade（n_is=16；僅樣本牆）。XAG／EUR H1 **已過 n_is≥100**（102／100）但雙非正邊。

診斷（凍結 knob、唔改閘）：
- **機制有真實 MRR |λ|×|r| 互相關＋淡化**（geom 過閘；≠ MRRC／HSARC／HSRC／GHARC；≠ MRR climax |λ|；≠ Amihud）。
- 多 H1 格過樣本閘，敗喺邊／OOS。**唔**改閘／knob。MRR×{r,|r|} 格陣完。

讀法：機制＝MRR 隱含知情交易強度 |λ| 與滯後絕對 mid 回報互相關；≠ MRRC 有號 r、≠ MRR |λ| 水平高潮、≠ HS 三路 S、≠ GH |λ|。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。MRR |λ|×|r| 有結構且多格過樣本閘，但邊／OOS 牆。MRR×{r,|r|} 格陣完。下一最短非同構＝**`espread-rspread-return-crosscorr-htf`**（(ES−RS) 知情選擇×r）。

---

## 3）證據

- `research/evidence/thick_edge_mrr_abs_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/mrr_abs_return_crosscorr_htf_v1.py`／`mrr_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/mrr-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/274 （stack on #273）
- 手交 ts_hk：`2026-12-11 05:36:33`
