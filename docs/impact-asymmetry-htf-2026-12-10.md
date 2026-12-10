# 百倍所需厚邊搜尋 — impact-asymmetry-htf — 2026-12-10

整理時間：2026-12-11 01:45（香港時間 UTC+8）  
Tracker：**AC-298**（父 **AC-131**；上游 perm-temp-impact-share 耗盡後最短下一層）  
誰做：本機工人 `bc-86e243a6-a159-55d2-9df4-517556216593` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ PTIS 水平份額**；**≠ TID 臨時 mid HL**；**≠ Kyle 永久 λ**；**≠ RHL HL-range 恢復**；**≠ DR 量回補 HL**；**≠ quote-slope 水平 λ**；**≠ PIN／ES−RS／Amihud／GH／MRR／HS／Gibbs／EDGE／ET／PS／FHT／AR／CS／Roll／VPIN／OFI／absorption／VDE／paused／假槓桿**。  
※ 族名鎖定 **`impact-asymmetry-htf`** — 有號量衝擊後買賣雙方永久殘餘份額不對稱：IAS=|μ_buy−μ_sell|（α=μ_buy−μ_sell）；高潮後淡化 → IasFade／With／Both。  
期望≠保證。

上游：perm-temp-impact-share-htf FAMILY_EXHAUSTED（0／24；抬升 0）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `impact-asymmetry-htf`（IAS：IAS_WIN=24；H1 PERM_H=12／H4=6；SHOCK_MULT=2.0；買賣雙方 clip((mid[j+H]−m0)/δ,0,2) 均值差之絕對值；≥CLIMAX_MULT·mean 後淡化 → IasFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`impact-convexity-htf`（永久殘餘份額對衝擊規模之非線性曲率；≠ IAS 買賣不對稱；≠ PTIS 水平份額；≠ TID 臨時 HL；≠ Kyle 線性 λ；≠ RHL／DR／QS；≠ PIN／ES−RS／Amihud／VPIN／OFI）。**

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

失敗標籤：`n_is`×24；`e_is_nonpos`×19；`e_oos_nonpos`×16；`is_ratio`×6；`oos_keep`×3。

近失：XAGUSD H1 IasWith n_is=11（e_is≈+0.952；e_oos≈+0.670；is_ratio≈1.42；oos_keep≈0.70；僅 `n_is<100`）；XAUUSD H1 IasWith n_is=6（正 e_is／e_oos；僅樣本牆）。其餘多數 n_is≪100（買賣永久份額不對稱高潮→淡化鏈樣本牆）。**唔**改閘／knob 湊過閘。

讀法：HTF 上買賣雙方永久殘餘完成事件同時落窗極稀，|μ_buy−μ_sell| 高潮相對 CLIMAX_MULT=2.0 極少觸發；遠低 n_is≥100。機制≠ PTIS 水平 mean(π)（幾何斷言已證路徑不同構，合成差 ≥0.2）；≠ TID 臨時 mid HL；≠ Kyle 永久 λ；≠ RHL range-HL；≠ DR 量回補 HL；≠ quote-slope 水平 λ。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。下一最短非同構層＝**`impact-convexity-htf`**。

---

## 3）證據

- `research/evidence/thick_edge_impact_asymmetry_htf_2026_12_10/`
- `lib/a6research/impact_asymmetry_htf_v1.py`／`impact_asymmetry_htf_strats_v1.py`
- 分支：`cursor/impact-asymmetry-htf-6593`
- PR：https://github.com/a6cow1631/a6cow/pull/212
- 手交 ts_hk：`2026-12-11 01:44:53`
