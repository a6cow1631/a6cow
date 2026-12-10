# 百倍所需厚邊搜尋 — pin-ekop-htf — 2026-12-10

整理時間：2026-12-11 01:28（香港時間 UTC+8）  
Tracker：**AC-289 續**（父 **AC-131**；上游 ES−RS 耗盡後最短下一層）  
誰做：本機工人 `bc-72fd19db-731e-5df4-b484-125b99f66d45` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ ES−RS**；**≠ MRR／HS／GH／Gibbs／EDGE／ET／PS／Amihud／FHT／AR／CS／Roll／VPIN／Kyle／OFI／absorption／VDE／paused／假槓桿**。  
※ 族名鎖定 **`pin-ekop-htf`** — EKOP PIN：時間塊 B／S 計數矩估計 α̂·μ̂／(α̂·μ̂＋2ε̂)；高潮後淡化 → PinFade／With／Both。  
期望≠保證。

上游：espread-rspread-htf FAMILY_EXHAUSTED（0／24；抬升 0）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `pin-ekop-htf`（EKOP PIN：PIN_WIN=24／PIN_BLOCK=4；PIN=αμ/(αμ+2ε)；≥CLIMAX_MULT·mean 後淡化 → PinFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`quote-slope-htf`（深度代理報價斜率／HL-range vs volume 彈性；≠ PIN；≠ ES−RS；≠ VPIN／OFI／Kyle…）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／iso／高階矩）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×21；`e_oos_nonpos`×16；`is_ratio`×8；`oos_keep`×3。

近失：最多 n_is≈21（EUR H1 Fade／Both）；XAG H1 With n_is=11 且 e_is>0 但 e_oos 崩。**唔**改閘／knob 湊過閘。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。下一最短非同構層＝**`quote-slope-htf`**。

---

## 3）證據

- `research/evidence/thick_edge_pin_ekop_htf_2026_12_10/`
- `lib/a6research/pin_ekop_htf_v1.py`／`pin_ekop_htf_strats_v1.py`
- 分支：`cursor/pin-ekop-htf-6d45`
- 手交 ts_hk：`2026-12-11 01:26:26`
