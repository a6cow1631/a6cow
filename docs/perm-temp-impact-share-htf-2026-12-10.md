# 百倍所需厚邊搜尋 — perm-temp-impact-share-htf — 2026-12-10

整理時間：2026-12-11 01:41（香港時間 UTC+8）  
Tracker：**AC-297**（父 **AC-131**；上游 temp-impact-decay 耗盡後最短下一層）  
誰做：本機工人 `bc-27e279d2-18f7-5b2d-9c5d-78874ef49910` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ TID 臨時 mid HL**；**≠ Kyle 永久 λ**；**≠ RHL HL-range 恢復**；**≠ DR 量回補 HL**；**≠ quote-slope 水平 λ**；**≠ PIN／ES−RS／Amihud／GH／MRR／HS／Gibbs／EDGE／ET／PS／FHT／AR／CS／Roll／VPIN／OFI／absorption／VDE／paused／假槓桿**。  
※ 族名鎖定 **`perm-temp-impact-share-htf`** — 有號量衝擊後 mid 永久殘餘份額：PTIS=mean(clip((mid[j+H]−m0)/δ,0,2))；高潮後淡化 → PtsFade／With／Both。  
期望≠保證。

上游：temp-impact-decay-htf FAMILY_EXHAUSTED（0／24；抬升 0）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `perm-temp-impact-share-htf`（PTIS：PTIS_WIN=24；H1 PERM_H=12／H4=6；SHOCK_MULT=2.0；有號量衝擊後固定視界 mid 永久殘餘份額；≥CLIMAX_MULT·mean 後淡化 → PtsFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`impact-asymmetry-htf`（買賣雙方永久殘餘份額不對稱；≠ PTIS 水平份額；≠ TID 臨時 HL；≠ Kyle 永久 λ；≠ RHL／DR／QS；≠ PIN／ES−RS／Amihud／VPIN／OFI）。**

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

失敗標籤：`n_is`×24；`e_is_nonpos`×21；`e_oos_nonpos`×19；`is_ratio`×5；`oos_keep`×2。

近失：XAGUSD H1 PtsWith n_is=2（e_is≈+0.324；e_oos≈+0.824；is_ratio≈0.394＜0.6）；EURUSD H1 PtsFade／Both 各 n_is=10（正 e_is；負 e_oos／oos_keep 崩）。其餘多數 n_is≪100（永久殘餘份額高潮→淡化鏈樣本牆）。**唔**改閘／knob 湊過閘。

讀法：HTF 上完成之永久殘餘份額序列相對平滑，相對 CLIMAX_MULT=2.0 極少觸發「高永久份額高潮→淡化」；遠低 n_is≥100。機制≠ TID 臨時 mid HL（幾何斷言已證路徑不同構）；≠ Kyle 永久 λ；≠ RHL range-HL；≠ DR 量回補 HL；≠ quote-slope 水平 λ。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。下一最短非同構層＝**`impact-asymmetry-htf`**。

---

## 3）證據

- `research/evidence/thick_edge_perm_temp_impact_share_htf_2026_12_10/`
- `lib/a6research/perm_temp_impact_share_htf_v1.py`／`perm_temp_impact_share_htf_strats_v1.py`
- 分支：`cursor/perm-temp-impact-share-htf-9910`
- 手交 ts_hk：`2026-12-11 01:41:18`
