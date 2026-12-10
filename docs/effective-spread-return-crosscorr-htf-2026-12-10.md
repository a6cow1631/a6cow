# 百倍所需厚邊搜尋 — effective-spread-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 03:56（香港時間 UTC+8）  
Tracker：**AC-335**（父 **AC-131**；上游 signed-quote-revision-abs-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ SQARC δ×|r|**；**≠ SQRC δ×r**；**≠ QAARC／QARC**；**≠ QRIARC／QRIRC**；**≠ QAR／QRI**；**≠ TARC／TAARC**；**≠ ES−RS intensity**；**≠ Amihud／Roll**；**≠ paused／假槓桿**。κ／ι／δ × r／|r| 報價格禁再開。  
※ 族名鎖定 **`effective-spread-return-crosscorr-htf`** — 相對有效價差 S=2|C−M|/M 與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → EsrcFade／With／Both。  
期望≠保證。

上游：signed-quote-revision-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；δ×|r| 有淡化但 n_is／邊牆；報價格完）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `effective-spread-return-crosscorr-htf`（ESRC：ESRC_WIN=24；lag-1 centered cross-corr of S=2|C−M|/M × r_lag；|ρ|≥CLIMAX_MULT·mean 後淡化 → EsrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`realized-spread-return-crosscorr-htf`（實現價差 RS×r；≠ ESRC S×r；≠ ES−RS intensity；≠ SQARC／SQRC；≠ Amihud／Roll）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／κ／ι／δ 報價同構格／假槓桿；≠ Amihud／Roll／ES−RS）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×20；`e_oos_nonpos`×13；`is_ratio`×7；`oos_keep`×2。

近失：XAG H4 EsrcFade（n_is=19；e_is≈+0.177；e_oos≈+0.248；is_ratio≈0.714 — 僅樣本牆）。最佳 n_is≈88（EUR H1；邊非正）。

診斷（凍結 knob、唔改閘）：
- **機制有真實 S×r 互相關＋淡化**：H1 climaxes≈829–908、fade_fires≈297–436；mean|ρ|≈0.181–0.190。
- vs SQARC H1 corr≈0.09–0.24（近低相關 — 相對有效價差≠有號修訂旗標）。
- 失敗主因＝n_is≪100（最佳≈88）＋邊非正。**唔**改閘／knob。報價格完；ES×r 本層耗盡。

讀法：機制＝相對有效價差與滯後有號 mid 回報互相關（流動性／衝擊連結）；≠ ES−RS 強度高潮；≠ Amihud |r|/V；≠ Roll cov。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。有效／相對價差×r 有強淡化但樣本／邊牆。下一最短非同構＝**`realized-spread-return-crosscorr-htf`**（實現價差 RS×r）。

---

## 3）證據

- `research/evidence/thick_edge_effective_spread_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/effective_spread_return_crosscorr_htf_v1.py`／`effective_spread_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/effective-spread-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/254（stack on #253）
- 手交 ts_hk：`2026-12-11 03:56:00`
