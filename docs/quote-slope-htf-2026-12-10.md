# 百倍所需厚邊搜尋 — quote-slope-htf — 2026-12-10

整理時間：2026-12-11 01:30（香港時間 UTC+8）  
Tracker：**AC-293**（父 **AC-131**；上游 PIN／ES−RS 耗盡後最短下一層）  
誰做：本機工人 `bc-f99ef238-9414-5b46-be54-b0f548604b76` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ PIN**；**≠ ES−RS**；**≠ MRR／HS／GH／Gibbs／EDGE／ET／PS／Amihud／FHT／AR／CS／Roll／VPIN／Kyle／OFI／absorption／VDE／paused／假槓桿**。  
※ 族名鎖定 **`quote-slope-htf`** — 深度代理報價斜率：λ=((H−L)/mid)/log1p(V)；QS=mean(λ)；高潮後淡化 → QsFade／With／Both。  
期望≠保證。

上游：pin-ekop-htf FAMILY_EXHAUSTED（0／24；抬升 0）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `quote-slope-htf`（QS：QS_WIN=24／QS_LAG=0；λ=((H−L)/mid)/log1p(V)；QS=mean(λ)；≥CLIMAX_MULT·mean 後淡化 → QsFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`resilience-half-life-htf`（薄簿衝擊後 HL-range 恢復半衰期；≠ quote-slope 水平 λ；≠ PIN／ES−RS／Amihud／Kyle…）。**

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

失敗標籤：`n_is`×24；`e_is_nonpos`×24；`e_oos_nonpos`×24。

近失：全 24 格 n_is=0（QS 高潮→淡化鏈 0 單／樣本牆）。**唔**改閘／knob 湊過閘。

讀法：相對 HL-range／log1p(V) 滾動均值在 HTF 上相對平滑，相對 CLIMAX_MULT=2.0 極少觸發高潮→淡化；遠低 n_is≥100。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。下一最短非同構層＝**`resilience-half-life-htf`**。

---

## 3）證據

- `research/evidence/thick_edge_quote_slope_htf_2026_12_10/`
- `lib/a6research/quote_slope_htf_v1.py`／`quote_slope_htf_strats_v1.py`
- 分支：`cursor/quote-slope-htf-4b76`
- 手交 ts_hk：`2026-12-11 01:28:45`
