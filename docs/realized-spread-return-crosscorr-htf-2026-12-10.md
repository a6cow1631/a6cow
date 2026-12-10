# 百倍所需厚邊搜尋 — realized-spread-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 03:59（香港時間 UTC+8）  
Tracker：**AC-336**（父 **AC-131**；上游 effective-spread-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ ESRC S×r**；**≠ ES−RS intensity**；**≠ SQARC／SQRC**；**≠ Amihud／Roll**；**≠ paused／假槓桿**。κ／ι／δ × r／|r| 報價格禁再開。  
※ 族名鎖定 **`realized-spread-return-crosscorr-htf`** — 相對實現價差 RS=2q(P−M_{t+τ})/M 與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → RsrcFade／With／Both。  
期望≠保證。

上游：effective-spread-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；S×r 有淡化但 n_is／邊牆）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `realized-spread-return-crosscorr-htf`（RSRC：RSRC_WIN=24；RS_TAU=1；lag-1 centered cross-corr of RS=2q(P−M_{t+τ})/M × r_lag；|ρ|≥CLIMAX_MULT·mean 後淡化 → RsrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`quoted-relative-spread-return-crosscorr-htf`（報價相對價差 (H−L)/M × r；≠ RSRC／ESRC；≠ ES−RS；≠ Amihud／Roll）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／κ／ι／δ 報價同構格／假槓桿；≠ ESRC／ES−RS／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×21；`e_is_nonpos`×20；`is_ratio`×13；`e_oos_nonpos`×11；`oos_keep`×3；`e_is_knife`×2。

近失：XAU H1 RsrcWith（n_is=102；e_is≈+0.059；e_oos≈+0.106；is_ratio≈0.556＜0.6 — 過樣本牆但 IS≪OOS）。最佳 n_is=102（XAU H1）。

診斷（凍結 knob、唔改閘）：
- **機制有真實 RS×r 互相關＋淡化**：H1 climaxes≈842–954、fade_fires≈433–524；mean|ρ|≈0.164–0.177。
- vs ESRC H1 corr≈−0.12–+0.02（近正交 — 實現價差≠有效價差）。
- 失敗主因＝邊非正／is_ratio＋多數 n_is牆。**唔**改閘／knob。ES×r／RS×r 價差×回報格完一半；下一＝報價相對價差。

讀法：機制＝相對實現價差（成交後 mid 移動）與滯後有號 mid 回報互相關；≠ ESRC 當下 |C−M|；≠ ES−RS 強度高潮。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。實現價差×r 有強淡化但樣本／穩定性牆。下一最短非同構＝**`quoted-relative-spread-return-crosscorr-htf`**（(H−L)/M × r）。

---

## 3）證據

- `research/evidence/thick_edge_realized_spread_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/realized_spread_return_crosscorr_htf_v1.py`／`realized_spread_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/realized-spread-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/255（stack on #254）
- 手交 ts_hk：`2026-12-11 03:59:00`
