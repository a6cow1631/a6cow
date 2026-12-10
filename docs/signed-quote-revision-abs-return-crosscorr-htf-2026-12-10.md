# 百倍所需厚邊搜尋 — signed-quote-revision-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 03:52（香港時間 UTC+8）  
Tracker：**AC-334**（父 **AC-131**；上游 signed-quote-revision-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ SQRC δ×r**；**≠ QAARC／QARC**；**≠ QRIARC／QRIRC**；**≠ QAR／QRI**；**≠ TARC／TAARC**；**≠ paused／假槓桿**。κ／ι × r／|r| 報價格禁再開。  
※ 族名鎖定 **`signed-quote-revision-abs-return-crosscorr-htf`** — 有號 mid 修訂 δ=sign(Δmid) 與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → SqarcFade／With／Both。  
期望≠保證。

上游：signed-quote-revision-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；δ×r 有淡化但 n_is／邊牆）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `signed-quote-revision-abs-return-crosscorr-htf`（SQARC：SQARC_WIN=24；REV_FLOOR=1e-5；lag-1 centered cross-corr of δ=sign(Δmid)×|r|_lag；|ρ|≥CLIMAX_MULT·mean 後淡化 → SqarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`effective-spread-return-crosscorr-htf`（有效／相對價差×r；≠ SQARC δ×|r|；≠ SQRC δ×r；≠ QAARC／QARC；≠ QRIARC／QRIRC；≠ QAR／QRI；≠ TARC／TAARC；≠ Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／κ／ι／δ×r 報價同構格／假槓桿）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_oos_nonpos`×16；`e_is_nonpos`×15；`oos_keep`×8；`is_ratio`×7。

近失：XAU H4 SqarcWith（n_is=22；e_is≈+0.081；e_oos≈+1.241；is_ratio≈0.065 — 樣本牆＋IS≪OOS）。最佳 n_is≈86（XAG H1）。

診斷（凍結 knob、唔改閘）：
- **機制有真實 δ×|r| 互相關＋淡化**：H1 climaxes≈806–936、fade_fires≈340–466；mean|ρ|≈0.164–0.181。
- vs SQRC／QAARC／QRIARC H1 corr≈−0.08–+0.07（近正交 — |r|≠signed r；sign≠flag／size）。
- 失敗主因＝n_is≪100（最佳≈86）＋邊非正／衰減。**唔**改閘／knob。δ×{|r|,r} 有號修訂格完；κ／ι／δ × r／|r| 報價格陣耗盡。

讀法：機制＝有號 mid 修訂方向與滯後絕對 mid 回報互相關（波動連結）；≠ SQRC 有號 r；≠ κ／ι。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。有號修訂×|r| 有強淡化但樣本／邊牆。下一最短非同構＝**`effective-spread-return-crosscorr-htf`**（有效／相對價差×r）。

---

## 3）證據

- `research/evidence/thick_edge_signed_quote_revision_abs_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/signed_quote_revision_abs_return_crosscorr_htf_v1.py`／`signed_quote_revision_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/signed-quote-revision-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/253（stack on #252）
- 手交 ts_hk：`2026-12-11 03:52:00`
