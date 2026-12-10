# 百倍所需厚邊搜尋 — quoted-relative-spread-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 04:05（香港時間 UTC+8）  
Tracker：**AC-337**（父 **AC-131**；上游 realized-spread-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ RSRC RS×r**；**≠ ESRC S×r**；**≠ ES−RS**；**≠ Amihud／Roll**；**≠ paused／假槓桿**。κ／ι／δ × r／|r| 報價格禁再開。  
※ 族名鎖定 **`quoted-relative-spread-return-crosscorr-htf`** — 報價相對價差 Q=(H−L)/M 與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → QrsrcFade／With／Both。  
期望≠保證。

上游：realized-spread-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；RS×r 有淡化但 n_is／is_ratio／邊牆）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `quoted-relative-spread-return-crosscorr-htf`（QRSRC：QRSRC_WIN=24；lag-1 centered cross-corr of Q=(H−L)/M × r_lag；|ρ|≥CLIMAX_MULT·mean 後淡化 → QrsrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`kyle-lambda-return-crosscorr-htf`（Kyle λ×r；≠ QRSRC／ESRC／RSRC；≠ Kyle intensity climax；≠ Amihud／Roll）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／κ／ι／δ 報價同構格／假槓桿；≠ ESRC／RSRC／ES−RS／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×17；`e_oos_nonpos`×17；`oos_keep`×5；`is_ratio`×3。

近失：XAG H1 QrsrcFade（n_is=56；e_is≈+0.111；e_oos≈+0.079 — 僅樣本牆）。最佳 n_is≈81（GBP H1；邊非正）。

診斷（凍結 knob、唔改閘）：
- **機制有真實 Q×r 互相關＋淡化**（geom 過閘；close=mid 時與 ESRC 分離；≠ RSRC／ES−RS／Amihud）。
- 失敗主因＝n_is≪100（最佳≈81）＋邊非正。**唔**改閘／knob。ES／RS／quoted 價差×回報格完。

讀法：機制＝報價相對高低差與滯後有號 mid 回報互相關；≠ 有效／實現價差。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。報價相對價差×r 有結構但樣本／邊牆。下一最短非同構＝**`kyle-lambda-return-crosscorr-htf`**（Kyle λ×r）。

---

## 3）證據

- `research/evidence/thick_edge_quoted_relative_spread_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/quoted_relative_spread_return_crosscorr_htf_v1.py`／`quoted_relative_spread_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/quoted-relative-spread-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/256（stack on #255）
- 手交 ts_hk：`2026-12-11 04:05:00`
