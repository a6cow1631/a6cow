# 百倍所需厚邊搜尋 — impact-term-structure-htf — 2026-12-10

整理時間：2026-12-11 01:53（香港時間 UTC+8）  
Tracker：**AC-300**（父 **AC-131**；上游 impact-convexity 耗盡後最短下一層）  
誰做：本機工人 `bc-3397fe29-49e1-5975-be6c-15069b57892a` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ ICX π-對-規模曲率**；**≠ IAS 買賣不對稱**；**≠ PTIS 單視界水平份額**；**≠ TID 臨時 mid HL**；**≠ Kyle 線性 λ**；**≠ RHL HL-range 恢復**；**≠ DR 量回補 HL**；**≠ quote-slope 水平 λ**；**≠ PIN／ES−RS／Amihud／GH／MRR／HS／Gibbs／EDGE／ET／PS／FHT／AR／CS／Roll／VPIN／OFI／absorption／VDE／paused／假槓桿**。  
※ 族名鎖定 **`impact-term-structure-htf`** — 有號量衝擊後短／長視界永久殘餘份額差距：ITS=|mean(π_S−π_L)|（H1 Hs=4／Hl=12；H4 Hs=2／Hl=6）；高潮後淡化 → ItsFade／With／Both。  
期望≠保證。

上游：impact-convexity-htf FAMILY_EXHAUSTED（0／24；抬升 0）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `impact-term-structure-htf`（ITS：ITS_WIN=24；H1 Hs=4／Hl=12；H4 Hs=2／Hl=6；SHOCK_MULT=2.0；完成 τ=π_S−π_L 後 |mean(τ)|；≥CLIMAX_MULT·mean 後淡化 → ItsFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 衝擊份額幾何族耗盡（TID／PTIS／IAS／ICX／ITS）。下一＝`quote-revision-intensity-htf`（Hasbrouck 式 mid 報價修訂強度；≠ ITS 短／長 π 差；≠ ICX／IAS／PTIS／TID／Kyle／RHL／DR／QS；≠ PIN／ES−RS／Amihud／VPIN／OFI）。**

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

失敗標籤：`n_is`×24；`e_is_nonpos`×15；`e_oos_nonpos`×18；`is_ratio`×3；`oos_keep`×8。

近失：XAUUSD H1 ItsWith n_is=34（e_is≈+0.180；e_oos≈+0.158；is_ratio≈1.14；oos_keep≈0.88；僅 `n_is<100`）；GBPUSD H1 ItsFade／Both n_is=38（正 e_is；oos_keep≈0.22＜0.5）。其餘多數 n_is≪100（短／長 π 差高潮→淡化鏈樣本牆）。**唔**改閘／knob 湊過閘。

讀法：HTF 上完成之(π_S,π_L)對同時落窗極稀，相對 CLIMAX_MULT=2.0 極少觸發「陡期限結構高潮→淡化」；最佳近失仍遠低 n_is≥100。機制≠ ICX π-對-規模曲率（幾何斷言已證路徑不同構）；≠ IAS 買賣 μ 差；≠ PTIS 單視界水平 mean(π)；≠ TID 臨時 mid HL；≠ Kyle 永久線性 λ；≠ RHL range-HL；≠ DR 量回補 HL；≠ quote-slope 水平 λ。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。衝擊份額幾何微變層（TID→PTIS→IAS→ICX→ITS）已耗盡。下一最短非同構機制層＝**`quote-revision-intensity-htf`**。

---

## 3）證據

- `research/evidence/thick_edge_impact_term_structure_htf_2026_12_10/`
- `lib/a6research/impact_term_structure_htf_v1.py`／`impact_term_structure_htf_strats_v1.py`
- 分支：`cursor/impact-term-structure-htf-892a`
- PR：https://github.com/a6cow1631/a6cow/pull/215
- 手交 ts_hk：`2026-12-11 01:53:31`
