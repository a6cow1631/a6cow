# 百倍所需厚邊搜尋 — pin-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 04:40（香港時間 UTC+8）  
Tracker：**AC-347**（父 **AC-131**；上游 pin-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ PINRC PIN×r**；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ PIN climax（PIN 水平）**；**≠ Amihud／Roll**；**≠ paused／假槓桿**。PIN×r 已耗盡。  
※ 族名鎖定 **`pin-abs-return-crosscorr-htf`** — EKOP moment PIN（PIN_WIN=24／PIN_BLOCK=4 時間塊 B/S）與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → PinarcFade／With／Both。  
期望≠保證。

上游：pin-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；EUR／GBP H1 n_is≥100 但邊／OOS 牆）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `pin-abs-return-crosscorr-htf`（PINARC：PINARC_WIN=24；PIN_WIN=24；PIN_BLOCK=4；lag-1 centered cross-corr of EKOP PIN × |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → PinarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`glosten-harris-return-crosscorr-htf`（GH λ×r；≠ PINARC／PINRC／PIN climax；≠ ABRC／ABARC；≠ VPINARC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／假槓桿；≠ PINRC／ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／PIN climax／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`e_oos_nonpos`×19；`e_is_nonpos`×17；`n_is`×15；`oos_keep`×5；`is_ratio`×4；`e_is_knife`×3。

近失：XAU H4 PinarcWith（n_is=17；e_is≈+0.376；e_oos≈+0.311；僅 n_is 牆）。XAU H1 PinarcWith（n_is=105；e_is knife／is_ratio）。最佳 n_is≈105（XAU H1）。

診斷（凍結 knob、唔改閘）：
- **機制有真實 PIN×|r| 互相關＋淡化**（geom 過閘；≠ PINRC／VPINARC／ABARC／OFIARC；≠ PIN climax 水平；≠ Amihud）。
- GBP／XAU／XAG H1 **已過 n_is≥100**，失敗主因＝邊／knife／OOS。**唔**改閘／knob。PIN×{r,|r|} 格完。

讀法：機制＝時間塊 EKOP PIN 與滯後絕對 mid 回報互相關；≠ PINRC 有號 r、≠ PIN 水平高潮、≠ VPIN 等量桶。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。PIN×|r| 有結構且部分格過樣本閘，但邊／OOS 牆。absorb×{r,|r|}＋PIN×{r,|r|} 格陣完。下一最短非同構＝**`glosten-harris-return-crosscorr-htf`**（GH λ×r）。

---

## 3）證據

- `research/evidence/thick_edge_pin_abs_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/pin_abs_return_crosscorr_htf_v1.py`／`pin_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/pin-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/266（stack on #265）
- 手交 ts_hk：`2026-12-11 04:40:00`
