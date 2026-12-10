# 百倍所需厚邊搜尋 — resilience-half-life-htf — 2026-12-10

整理時間：2026-12-11 01:33（香港時間 UTC+8）  
Tracker：**AC-294**（父 **AC-131**；上游 quote-slope 耗盡後最短下一層）  
誰做：本機工人 `bc-832da002-4797-5461-beeb-8fbefbb85f52` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ quote-slope 水平 λ**；**≠ PIN／ES−RS／Amihud／Kyle／GH／MRR／HS／Gibbs／EDGE／ET／PS／FHT／AR／CS／Roll／VPIN／OFI／absorption／VDE／paused／假槓桿**；**≠ MEANREV_STAT OU half-life**。  
※ 族名鎖定 **`resilience-half-life-htf`** — 薄簿衝擊後 HL-range 恢復半衰期：RHL=mean(HL)；高潮後淡化 → RhlFade／With／Both。  
期望≠保證。

上游：quote-slope-htf FAMILY_EXHAUSTED（0／24；抬升 0）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `resilience-half-life-htf`（RHL：RHL_WIN=24；H1 RHL_MAX=12／H4=6；THIN_FRAC=0.50；薄簿＋HL-range 衝擊後半超量程恢復半衰期；≥CLIMAX_MULT·mean 後淡化 → RhlFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`depth-replenishment-htf`（薄簿衝擊後量／深度回補速率；≠ HL-range 恢復半衰期；≠ quote-slope 水平 λ；≠ PIN／ES−RS／Amihud／Kyle…）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／iso／高階矩／MEANREV_STAT）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×24；`e_oos_nonpos`×24。

近失：全 24 格 n_is=0（薄簿衝擊→RHL 高潮→淡化鏈 0 單／樣本牆）。**唔**改閘／knob 湊過閘。

讀法：HTF 上完成之 HL 序列相對平滑，相對 CLIMAX_MULT=2.0 極少觸發「慢韌性高潮→淡化」；遠低 n_is≥100。機制≠ quote-slope 水平 λ（幾何斷言已證路徑不同構）。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。下一最短非同構層＝**`depth-replenishment-htf`**。

---

## 3）證據

- `research/evidence/thick_edge_resilience_half_life_htf_2026_12_10/`
- `lib/a6research/resilience_half_life_htf_v1.py`／`resilience_half_life_htf_strats_v1.py`
- 分支：`cursor/resilience-half-life-htf-5f52`
- 手交 ts_hk：`2026-12-11 01:31:45`
