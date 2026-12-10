# 百倍所需厚邊搜尋 — quote-revision-intensity-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 03:42（香港時間 UTC+8）  
Tracker：**AC-330**（父 **AC-131**；上游 quote-arrival-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ QARC κ×r**；**≠ QAR／QRI 平均強度高潮**；**≠ TARC／TAARC**；**≠ paused／假槓桿**。  
※ 族名鎖定 **`quote-revision-intensity-return-crosscorr-htf`** — flow-gated |Δmid|/mid 修訂**量級** ι 與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → QrircFade／With／Both。  
期望≠保證。

上游：quote-arrival-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；κ×r 有淡化但 n_is 牆）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `quote-revision-intensity-return-crosscorr-htf`（QRIRC：QRIRC_WIN=24；FLOW_MULT=1.5；lag-1 centered cross-corr of flow-gated |Δmid|/mid size ι×signed r_lag；|ρ|≥CLIMAX_MULT·mean 後淡化 → QrircFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`quote-revision-intensity-abs-return-crosscorr-htf`（ι×|r|；≠ QRIRC ι×r；≠ QARC κ×r；≠ QAR／QRI；≠ TARC／TAARC；≠ UVARC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／成交到達旗標×回報／QARC／假槓桿）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_oos_nonpos`×22；`oos_keep`×13；`e_is_nonpos`×11；`is_ratio`×2。

近失：XAG H1 QrircFade（n_is=46；e_is≈+0.155；e_oos≈−0.194；oos_keep≈−1.25 — 樣本牆＋OOS 翻負）。

診斷（凍結 knob、唔改閘）：
- **機制有真實 ι×signed-r 互相關＋淡化**：H1 climaxes≈722–830、fade_fires≈156–276；mean|ρ|≈0.246–0.264。
- vs QARC H1 corr≈0.05–0.20（相關但 size≠flag）；vs QRI corr≈−0.18–+0.01（近正交 — |ρ|≠平均強度）。
- 失敗主因＝n_is≪100（最佳≈50）＋OOS 非正／衰減。**唔**改閘／knob。

讀法：機制＝Hasbrouck 式 flow-gated 修訂**量級**與滯後有號 mid 回報互相關；≠ QARC 0/1 旗標；≠ QRI 平均強度高潮；≠ TARC／TAARC。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。修訂量級×有號 r 有強淡化但樣本／OOS 牆。下一最短非同構＝**`quote-revision-intensity-abs-return-crosscorr-htf`**（ι×|r|）。

---

## 3）證據

- `research/evidence/thick_edge_quote_revision_intensity_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/quote_revision_intensity_return_crosscorr_htf_v1.py`／`quote_revision_intensity_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/quote-revision-intensity-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/249（stack on #248）
- 手交 ts_hk：`2026-12-11 03:41:29`
