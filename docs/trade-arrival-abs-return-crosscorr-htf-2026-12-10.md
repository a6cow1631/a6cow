# 百倍所需厚邊搜尋 — trade-arrival-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 03:38（香港時間 UTC+8）  
Tracker：**AC-328**（父 **AC-131**；上游 trade-arrival-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ TARC λ×r**；**≠ UVRC V×r**；**≠ TAI 平均到達強度**；**≠ TSARC／UVARC／SVARC／SVRC／TSRC**；**≠ paused／假槓桿**。  
※ 族名鎖定 **`trade-arrival-abs-return-crosscorr-htf`** — 成交到達旗標 λ=1{V≥floor} 與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → TaarcFade／With／Both。  
期望≠保證。

上游：trade-arrival-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；HTF λ≡1 飽和／n_is=0）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層（確認 |r| 同伴是否同樣飽和）。

---

## 一句

**族 `trade-arrival-abs-return-crosscorr-htf`（TAARC：TAARC_WIN=24；VOL_FLOOR=1.0；lag-1 centered cross-corr of λ=1{V≥floor}×|r|_lag；count-event×abs-move；|ρ|≥CLIMAX_MULT·mean 後淡化 → TaarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ **跳過其餘到達旗標×回報同構格**。下一＝`quote-arrival-return-crosscorr-htf`（報價／mid 修訂到達×有號 r；≠ TAARC／TARC λ；≠ QAR 平均修訂強度；≠ UVRC／TAI／TSARC／UVARC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／量符號格陣／到達強度族／規模矩／假槓桿）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×24；`e_oos_nonpos`×24。

近失：無（全格 n_is=0；e_is=e_oos=0）— 與 TARC 同型全滅。

診斷（凍結 knob、唔改閘）：
- **HTF tick_volume 飽和重演**：λ≡1 → var(λ)≈0 → ρ≡0（|r| 同伴同樣死）。
- 幾何單元可分 TARC／UVARC／TSARC／TAI；真數據 count-flag 無變異。**唔**改閘／knob。
- **建議**：禁再開其餘 trade-arrival-flag × {r,|r|,…} 同構格。

讀法：機制＝到達**有無**×滯後絕對 mid 回報；≠ TARC 有號 r；≠ UVARC 量級×|r|。喺 HTF 上與 TARC 同一飽和牆。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。λ×{|r|,r} 到達旗標格陣已雙確認飽和。下一最短非同構＝**`quote-arrival-return-crosscorr-htf`**（報價修訂到達×有號 r；離開 trade-arrival-flag）。

---

## 3）證據

- `research/evidence/thick_edge_trade_arrival_abs_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/trade_arrival_abs_return_crosscorr_htf_v1.py`／`trade_arrival_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/trade-arrival-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/247
- 手交 ts_hk：`2026-12-11 03:37:08`
