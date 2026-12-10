# 百倍所需厚邊搜尋 — trade-arrival-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 03:36（香港時間 UTC+8）  
Tracker：**AC-327**（父 **AC-131**；上游 unsigned-volume-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ UVRC V×r**；**≠ TAI 平均到達強度高潮**；**≠ TSARC／UVARC／SVARC／SVRC／TSRC**；**≠ UVAC／SVAC／TSA**；**≠ Amihud／Kyle／OFI／RVOL**；**≠ paused／假槓桿**。  
※ 族名鎖定 **`trade-arrival-return-crosscorr-htf`** — 成交到達旗標 λ=1{V≥floor} 與有號 mid 回報 r 之 lag-1 **中心化互相關**（count-event×direction；≠ 量級）；|ρ| 高潮後淡化 → TarcFade／With／Both。  
期望≠保證。

上游：unsigned-volume-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；V×r 真但 n_is／邊牆；量／符號×回報格陣已耗盡）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `trade-arrival-return-crosscorr-htf`（TARC：TARC_WIN=24；VOL_FLOOR=1.0；lag-1 centered cross-corr of λ=1{V≥floor}×signed r_lag；count-event；|ρ|≥CLIMAX_MULT·mean 後淡化 → TarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`trade-arrival-abs-return-crosscorr-htf`（λ×|r|；≠ TARC λ×r；≠ UVRC／UVARC／TAI；≠ TSARC／SVARC／SVRC／TSRC；≠ UVAC／SVAC／TSA；≠ Amihud／Kyle／OFI／RVOL）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／量符號格陣／到達強度族／規模矩／報價時序／衝擊份額／假槓桿）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×24；`e_oos_nonpos`×24。

近失：無（全格 n_is=0；e_is=e_oos=0）— 信號層全滅。

診斷（凍結 knob、唔改閘）：
- **HTF tick_volume 飽和**：幾乎每根 bar V≥floor → λ≡1 → var(λ)≈0 → ρ≡0。
- H1 climaxes=0、fade_fires=0（EUR／GBP／XAU／XAG 全同）；mean|ρ|=0。
- 幾何單元測試可分 UVRC／TAI／格陣同伴；真數據上 count-flag 無變異。**唔**改閘／knob。

讀法：機制＝成交到達**有無**與滯後有號 mid 回報互相關；≠ UVRC 量級×r；≠ TAI 平均到達強度高潮。喺 HTF M5→H1／H4 重採後 tick_volume 幾乎常在，旗標無資訊。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。到達旗標×有號 r 喺 HTF 飽和死。下一最短非同構＝**`trade-arrival-abs-return-crosscorr-htf`**（λ×|r|；預期同樣飽和風險，仍按格陣最短層探測）。

---

## 3）證據

- `research/evidence/thick_edge_trade_arrival_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/trade_arrival_return_crosscorr_htf_v1.py`／`trade_arrival_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/trade-arrival-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/246
- 手交 ts_hk：`2026-12-11 03:34:37`
