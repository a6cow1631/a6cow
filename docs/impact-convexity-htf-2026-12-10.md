# 百倍所需厚邊搜尋 — impact-convexity-htf — 2026-12-10

整理時間：2026-12-11 01:50（香港時間 UTC+8）  
Tracker：**AC-299**（父 **AC-131**；上游 impact-asymmetry 耗盡後最短下一層）  
誰做：本機工人 `bc-f62f4000-feb5-56c6-8406-650500771fe2` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ IAS 買賣不對稱**；**≠ PTIS 水平份額**；**≠ TID 臨時 mid HL**；**≠ Kyle 線性 λ**；**≠ RHL HL-range 恢復**；**≠ DR 量回補 HL**；**≠ quote-slope 水平 λ**；**≠ PIN／ES−RS／Amihud／GH／MRR／HS／Gibbs／EDGE／ET／PS／FHT／AR／CS／Roll／VPIN／OFI／absorption／VDE／paused／假槓桿**。  
※ 族名鎖定 **`impact-convexity-htf`** — 有號量衝擊後永久殘餘份額對衝擊規模之非線性曲率：ICX=|κ|，κ=mean(π|large)−mean(π|small)（可辨時用 OLS β2）；高潮後淡化 → IcxFade／With／Both。  
期望≠保證。

上游：impact-asymmetry-htf FAMILY_EXHAUSTED（0／24；抬升 0）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `impact-convexity-htf`（ICX：ICX_WIN=24；H1 PERM_H=12／H4=6；SHOCK_MULT=2.0；完成(π,z)後中位分割／OLS β2 曲率 κ；≥CLIMAX_MULT·mean 後淡化 → IcxFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`impact-term-structure-htf`（短／長視界永久殘餘份額差距＝永久衝擊期限結構；≠ ICX π-對-規模曲率；≠ IAS 買賣不對稱；≠ PTIS 單視界水平；≠ TID 臨時 HL；≠ Kyle 線性 λ；≠ RHL／DR／QS；≠ PIN／ES−RS／Amihud／VPIN／OFI）。**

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

失敗標籤：`n_is`×24；`e_is_nonpos`×16；`e_oos_nonpos`×16；`is_ratio`×5；`oos_keep`×6。

近失：EURUSD H1 IcxWith n_is=48（e_is≈+0.185；e_oos≈+0.165；is_ratio≈1.12；oos_keep≈0.89；僅 `n_is<100`）；XAUUSD H1 IcxWith n_is=45（正 e；is_ratio≈0.18＜0.6）；XAUUSD H1 IcxFade／Both n_is=45（oos_keep≈0.20＜0.5）。其餘多數 n_is≪100（π-對-規模曲率高潮→淡化鏈樣本牆）。**唔**改閘／knob 湊過閘。

讀法：HTF 上完成之(π,|s|)對同時落窗極稀，相對 CLIMAX_MULT=2.0 極少觸發「高曲率高潮→淡化」；最佳近失仍遠低 n_is≥100。機制≠ IAS 買賣 μ 差（幾何斷言已證路徑不同構）；≠ PTIS 水平 mean(π)；≠ TID 臨時 mid HL；≠ Kyle 永久線性 λ；≠ RHL range-HL；≠ DR 量回補 HL；≠ quote-slope 水平 λ。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。下一最短非同構層＝**`impact-term-structure-htf`**。

---

## 3）證據

- `research/evidence/thick_edge_impact_convexity_htf_2026_12_10/`
- `lib/a6research/impact_convexity_htf_v1.py`／`impact_convexity_htf_strats_v1.py`
- 分支：`cursor/impact-convexity-htf-1fe2`
- PR：https://github.com/a6cow1631/a6cow/pull/214
- 手交 ts_hk：`2026-12-11 01:49:28`
