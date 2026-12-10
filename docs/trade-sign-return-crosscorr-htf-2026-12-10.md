# 百倍所需厚邊搜尋 — trade-sign-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 03:30（香港時間 UTC+8）  
Tracker：**AC-322**（父 **AC-131**；上游 signed-volume-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ SVRC s×r（量級加權）**；**≠ UVAC／SVAC／TSA 自相關**；**≠ 回報自相關 alone**；**≠ STAI／SVAI／VAI／TAI**；**≠ OFI／Kyle／Amihud／RVOL**；**≠ paused／假槓桿**；**≠ HIGHER_MOMENT_JUMP**。  
※ 族名鎖定 **`trade-sign-return-crosscorr-htf`** — 成交符號 σ=sign(s) 與 mid 回報 lag-1 **中心化互相關**（size-blind）；|ρ| 高潮後淡化 → TsrcFade／With／Both。  
期望≠保證。

上游：signed-volume-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；有淡化但 n_is／邊牆）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `trade-sign-return-crosscorr-htf`（TSRC：TSRC_WIN=24；VOL_FLOOR=1.0；lag-1 centered cross-corr of σ=sign(s)×r_lag；size-blind；|ρ|≥CLIMAX_MULT·mean 後淡化 → TsrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`signed-volume-abs-return-crosscorr-htf`（s 與 |r| lag-1 互相關；≠ TSRC／SVRC 有號回報；≠ UVAC／SVAC／TSA；≠ Amihud |r|/V；≠ Kyle／OFI）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／自相關三連／SVRC／到達率族／規模矩／報價時序／衝擊份額）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×18；`e_oos_nonpos`×16；`oos_keep`×6；`is_ratio`×5。

近失：XAG H4 TsrcWith（n_is=17；e_is≈+0.919；e_oos≈+0.106；oos_keep≈0.116≪0.5 — 樣本牆＋OOS 衰減）；XAU H1 TsrcFade／Both（n_is=84；e_is≈+0.188；e_oos≈+0.017；oos_keep≈0.089）。

診斷（凍結 knob、唔改閘）：
- **機制有真實 σ×r 互相關＋淡化**：H1 climaxes≈877–911、fade_fires≈388–447。
- TSRC 有界≈[−1,1]（EUR H1 mean≈−0.062、mean|ρ|≈0.167）；vs SVRC H1 corr≈0.80–0.83（相關但 size-poison 路徑可分）。
- 失敗主因＝n_is≪100＋邊非正／OOS 衰減＋成本×1.5。**唔**改閘／knob。

讀法：機制＝成交符號（忽略量級）與滯後 mid 回報互相關 |ρ| 高潮後淡化；≠ SVRC 量級加權 s×r；≠ TSA 符號自相關；≠ UVAC／SVAC；≠ 純回報自相關；≠ STAI／SVAI／VAI／TAI／OFI／Kyle／Amihud。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。自相關三連＋s×r＋σ×r 互相關皆 0／24。下一最短非同構＝**`signed-volume-abs-return-crosscorr-htf`**（s 與絕對回報 |r|）。

---

## 3）證據

- `research/evidence/thick_edge_trade_sign_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/trade_sign_return_crosscorr_htf_v1.py`／`trade_sign_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/trade-sign-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/241
- 手交 ts_hk：`2026-12-11 03:17:28`
