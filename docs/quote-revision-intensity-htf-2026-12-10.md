# 百倍所需厚邊搜尋 — quote-revision-intensity-htf — 2026-12-10

整理時間：2026-12-11 01:57（香港時間 UTC+8）  
Tracker：**AC-301**（父 **AC-131**；上游 impact-term-structure 耗盡後最短下一層）  
誰做：本機工人 `bc-e2030793-21dc-53b3-85d3-2cbd8d245422` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ ITS 短／長 π 差**；**≠ ICX π-對-規模曲率**；**≠ IAS 買賣不對稱**；**≠ PTIS 單視界水平份額**；**≠ TID 臨時 mid HL**；**≠ Kyle 線性 λ**；**≠ RHL HL-range 恢復**；**≠ DR 量回補 HL**；**≠ quote-slope 水平 λ**；**≠ PIN／ES−RS／Amihud／GH／MRR／HS／Gibbs／EDGE／ET／PS／FHT／AR／CS／Roll／VPIN／OFI／absorption／VDE／paused／假槓桿**。  
※ 族名鎖定 **`quote-revision-intensity-htf`** — Hasbrouck 式 mid 報價修訂強度：有號量流量閘後 |Δmid|/mid 條件均值；高潮後淡化 → QriFade／With／Both。  
期望≠保證。

上游：impact-term-structure-htf FAMILY_EXHAUSTED（0／24；抬升 0；衝擊份額幾何族 TID→PTIS→IAS→ICX→ITS 耗盡）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `quote-revision-intensity-htf`（QRI：QRI_WIN=24；FLOW_MULT=1.5；條件 mean(|Δmid|/mid｜流量閘)；≥CLIMAX_MULT·mean 後淡化 → QriFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`trade-quote-ratio-htf`（Hasbrouck 式成交／報價修訂活動比；≠ QRI |Δmid|/mid 強度；≠ ITS／ICX／IAS／PTIS／TID／Kyle／RHL／DR／QS；≠ PIN／ES−RS／Amihud／VPIN／OFI）。**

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

失敗標籤：`n_is`×24；`e_is_nonpos`×20；`e_oos_nonpos`×22；`oos_keep`×4；`is_ratio`×2。

近失：XAUUSD H1 QriFade／Both n_is=2（e_is≈+1.95；e_oos=0；僅 `n_is`＋OOS 空）；GBPUSD H1 QriFade／Both n_is=1（正 e_is；e_oos=0）。其餘多數 n_is=0（流量閘→修訂高潮→淡化鏈樣本牆）。**唔**改閘／knob 湊過閘。

讀法：HTF 上「先有號量流量閘、再量 mid 修訂強度高潮後淡化」觸發極稀；最佳近失仍遠低 n_is≥100。機制≠ ITS 短／長永久殘餘份額差（幾何斷言已證路徑不同構）；≠ ICX π-對-規模曲率；≠ IAS 買賣 μ 差；≠ PTIS 單視界水平 mean(π)；≠ TID 臨時 mid HL；≠ Kyle 永久線性 λ；≠ RHL range-HL；≠ DR 量回補 HL；≠ quote-slope 水平 λ=((H−L)/mid)/log1p(V)。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。下一最短非同構機制層＝**`trade-quote-ratio-htf`**。

---

## 3）證據

- `research/evidence/thick_edge_quote_revision_intensity_htf_2026_12_10/`
- `lib/a6research/quote_revision_intensity_htf_v1.py`／`quote_revision_intensity_htf_strats_v1.py`
- 分支：`cursor/quote-revision-intensity-htf-5422`
- PR：https://github.com/a6cow1631/a6cow/pull/216
- 手交 ts_hk：`2026-12-11 01:57:02`
