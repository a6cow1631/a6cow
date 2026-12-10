# 百倍所需厚邊搜尋 — glosten-harris-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 04:45（香港時間 UTC+8）  
Tracker：**AC-348**（父 **AC-131**；上游 pin-abs-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ PINRC／PINARC**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ GH climax（S=2(|λ|mean|s|+|ψ|) 水平）**；**≠ Amihud／Roll**；**≠ paused／假槓桿**。PIN×{r,|r|} 格已耗盡。  
※ 族名鎖定 **`glosten-harris-return-crosscorr-htf`** — GH |λ|（OLS r=α+λ·s+ψ·Δq；GH_WIN=24）與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → GhrcFade／With／Both。  
期望≠保證。

上游：pin-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；PIN×{r,|r|} 格完）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `glosten-harris-return-crosscorr-htf`（GHRC：GHRC_WIN=24；GH_WIN=24；lag-1 centered cross-corr of GH |λ| × r；|ρ|≥CLIMAX_MULT·mean 後淡化 → GhrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`glosten-harris-abs-return-crosscorr-htf`（GH |λ|×|r|；≠ GHRC／GH climax；≠ PINARC／PINRC；≠ KLRC／KLARC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／PIN×{r,|r|}／假槓桿；≠ PINRC／PINARC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／GH climax／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`e_oos_nonpos`×20；`e_is_nonpos`×19；`n_is`×12；`oos_keep`×4；`is_ratio`×3；`e_is_knife`×2。

近失：XAU H4 GhrcWith（n_is=26；e_is≈+0.361；e_oos≈+0.308；僅 n_is 牆）。最佳 n_is≈116（XAU H1；邊非正／is_ratio）。EUR／GBP／XAG H1 亦過 n_is≥100。

診斷（凍結 knob、唔改閘）：
- **機制有真實 GH |λ|×r 互相關＋淡化**（geom 過閘；≠ PINRC／PINARC／KLRC／OFIRC；≠ GH climax S；≠ Amihud）。
- 多個 H1 **已過 n_is≥100**，失敗主因＝邊／OOS。**唔**改閘／knob。PIN 格＋GH×r 完。

讀法：機制＝GH 逆向選擇 |λ| 與滯後有號 mid 回報互相關；≠ GH 價差 S 水平高潮、≠ Kyle |dP|/|Σs|、≠ PIN。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。GH |λ|×r 有結構且多格過樣本閘，但邊／OOS 牆。下一最短非同構＝**`glosten-harris-abs-return-crosscorr-htf`**（GH |λ|×|r|）。

---

## 3）證據

- `research/evidence/thick_edge_glosten_harris_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/glosten_harris_return_crosscorr_htf_v1.py`／`glosten_harris_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/glosten-harris-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/267（stack on #266）
- 手交 ts_hk：`2026-12-11 04:45:00`
