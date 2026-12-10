# 百倍所需厚邊搜尋 — pin-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 04:35（香港時間 UTC+8）  
Tracker：**AC-346**（父 **AC-131**；上游 absorption-abs-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ ABRC／ABARC**；**≠ VPINRC／VPINARC**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ PIN climax（PIN 水平）**；**≠ Amihud／Roll**；**≠ paused／假槓桿**。吸收×{r,|r|} 格已耗盡。  
※ 族名鎖定 **`pin-return-crosscorr-htf`** — EKOP moment PIN（PIN_WIN=24／PIN_BLOCK=4 時間塊 B/S）與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → PinrcFade／With／Both。  
期望≠保證。

上游：absorption-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；α×|r| 有淡化但 n_is／邊牆；α×{r,|r|} 格完）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `pin-return-crosscorr-htf`（PINRC：PINRC_WIN=24；PIN_WIN=24；PIN_BLOCK=4；lag-1 centered cross-corr of EKOP PIN × r；|ρ|≥CLIMAX_MULT·mean 後淡化 → PinrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`pin-abs-return-crosscorr-htf`（PIN×|r|；≠ PINRC／PIN climax；≠ ABRC／ABARC；≠ VPINARC／VPINRC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×{r,|r|}／absorb×{r,|r|}／假槓桿；≠ ABRC／ABARC／VPINRC／VPINARC／KLRC／KLARC／OFIRC／OFIARC／PIN climax／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`e_oos_nonpos`×19；`e_is_nonpos`×19；`n_is`×18；`oos_keep`×5；`is_ratio`×5。

近失：EUR H1 PinrcFade（n_is=105 過樣本閘；e_is≈+0.062；e_oos 非正／oos_keep 牆）。GBP H1 n_is=107 同樣邊牆。最佳 n_is≈107（GBP H1）。

診斷（凍結 knob、唔改閘）：
- **機制有真實 PIN×r 互相關＋淡化**（geom 過閘；≠ ABRC／ABARC／VPINRC／OFIRC；≠ PIN climax 水平；≠ Amihud）。
- EUR／GBP H1 **已過 n_is≥100**，失敗主因＝邊／OOS 衰減。**唔**改閘／knob。吸收格＋PIN×r 完。

讀法：機制＝時間塊 EKOP PIN 與滯後有號 mid 回報互相關；≠ PIN 水平高潮、≠ VPIN 等量桶、≠ 吸收 α。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。PIN×r 有結構且部分格過樣本閘，但邊／OOS 牆。下一最短非同構＝**`pin-abs-return-crosscorr-htf`**（PIN×|r|）。

---

## 3）證據

- `research/evidence/thick_edge_pin_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/pin_return_crosscorr_htf_v1.py`／`pin_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/pin-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/265（stack on #264）
- 手交 ts_hk：`2026-12-11 04:35:00`
