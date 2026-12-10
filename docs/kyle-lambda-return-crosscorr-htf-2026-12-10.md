# 百倍所需厚邊搜尋 — kyle-lambda-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 04:09（香港時間 UTC+8）  
Tracker：**AC-338**（父 **AC-131**；上游 quoted-relative-spread-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ QRSRC Q×r**；**≠ ESRC S×r**；**≠ RSRC RS×r**；**≠ Kyle intensity climax（proxy）**；**≠ Amihud／Roll**；**≠ paused／假槓桿**。價差×r 格已耗盡；κ／ι／δ × r／|r| 報價格禁再開。  
※ 族名鎖定 **`kyle-lambda-return-crosscorr-htf`** — Kyle λ=|ΔP|/|Σs|（IMPACT_WIN=4）與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → KlrcFade／With／Both。  
期望≠保證。

上游：quoted-relative-spread-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；Q×r 有淡化但 n_is／邊牆；ES／RS／quoted 價差×r 格完）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `kyle-lambda-return-crosscorr-htf`（KLRC：KLRC_WIN=24；IMPACT_WIN=4；lag-1 centered cross-corr of λ=|ΔP|/|Σs| × r；|ρ|≥CLIMAX_MULT·mean 後淡化 → KlrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`ofi-return-crosscorr-htf`（OFI×r；≠ KLRC／QRSRC／ESRC／RSRC；≠ Kyle intensity；≠ Amihud／Roll）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／κ／ι／δ 報價同構格／價差×r 同構格／假槓桿；≠ QRSRC／ESRC／RSRC／Kyle intensity climax／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×21；`e_oos_nonpos`×19；`is_ratio`×4；`e_is_knife`×2。

近失：GBP H4 KlrcWith（n_is=18；e_is≈+0.235；e_oos≈+0.329 — 僅樣本牆）。最佳 n_is≈72（XAU H1 Fade／Both；e_is knife＋is_ratio）。

診斷（凍結 knob、唔改閘）：
- **機制有真實 λ×r 互相關＋淡化**（geom 過閘；≠ QRSRC／ESRC；≠ Kyle intensity level；≠ Amihud）。
- 失敗主因＝n_is≪100（最佳≈72）＋邊非正。**唔**改閘／knob。價差×r 格完；本層 Kyle λ×r 亦耗盡。

讀法：機制＝衝擊價差／有號量（Kyle λ）與滯後有號 mid 回報互相關；≠ 價差寬度族、≠ λ 水平 climax。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。Kyle λ×r 有結構但樣本／邊牆。下一最短非同構＝**`ofi-return-crosscorr-htf`**（OFI×r）。

---

## 3）證據

- `research/evidence/thick_edge_kyle_lambda_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/kyle_lambda_return_crosscorr_htf_v1.py`／`kyle_lambda_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/kyle-lambda-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/257（stack on #256）
- 手交 ts_hk：`2026-12-11 04:09:00`
