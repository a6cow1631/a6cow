# 百倍所需厚邊搜尋 — signed-volume-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 03:25（香港時間 UTC+8）  
Tracker：**AC-321**（父 **AC-131**；上游 unsigned-volume-autocorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ UVAC centered autocorr of V**；**≠ SVAC autocorr of s**；**≠ TSA autocorr of sign(s)**；**≠ 回報自相關 alone**；**≠ STAI／SVAI／VAI／TAI**；**≠ OFI**；**≠ Kyle**；**≠ Amihud |r|/V**；**≠ RVOL**；**≠ SVP**；**≠ TSK／TSS／TSD／TS**；**≠ LTS 族**；**≠ TD**；**≠ QD／QAR／TQR／QRI**；**≠ ITS／ICX／IAS／PTIS／TID**；**≠ paused／假槓桿**；**≠ HIGHER_MOMENT_JUMP**。  
※ 族名鎖定 **`signed-volume-return-crosscorr-htf`** — 簽署量 s 與 mid 回報 r 之 lag-1 **中心化互相關**：ρ=mean((s−μ_s)(r_lag−μ_r))/√(var_s·var_r)；|ρ| 高潮後淡化 → SvrcFade／With／Both。  
期望≠保證。

上游：unsigned-volume-autocorr-htf FAMILY_EXHAUSTED（0／24；量叢集真但 n_is／邊牆）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `signed-volume-return-crosscorr-htf`（SVRC：SVRC_WIN=24；VOL_FLOOR=1.0；lag-1 centered cross-corr of s×r_lag；|ρ|≥CLIMAX_MULT·mean 後淡化 → SvrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`trade-sign-return-crosscorr-htf`（σ=sign(s) 與 mid 回報 lag-1 互相關；≠ SVRC 量級加權；≠ UVAC／SVAC／TSA 自相關；≠ 回報自相關；≠ STAI／SVAI／VAI／TAI／OFI／Kyle／Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／iso／高階矩／MEANREV_STAT／衝擊份額／報價時序／成交等待／規模矩／大單份額／到達率族／符號自相關／簽署量自相關／未簽署量自相關）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_oos_nonpos`×17；`e_is_nonpos`×14；`oos_keep`×7；`is_ratio`×4；`e_is_knife`×1。

近失：XAG H4 SvrcWith（n_is=15；e_is≈+0.112；e_oos≈+0.080；oos_keep≈0.72 — 只卡樣本牆）；XAU H4 SvrcFade／Both（n_is=22；e_is≈+0.097；e_oos≈+0.057；oos_keep≈0.59）。

診斷（凍結 knob、唔改閘）：
- **機制有真實 s×r 互相關＋淡化**：H1 climaxes≈802–968、fade_fires≈349–415；H4 climaxes≈161–205、fade_fires≈33–63。
- SVRC 有界≈[−1,1]（EUR H1 mean≈−0.075、mean|ρ|≈0.202）；vs UVAC H1 corr≈−0.04–0.03（近正交）；vs SVAC corr≈0.31–0.35（部分重疊但仍可分）。
- 失敗主因＝一日一單 → n_is≪100（全格；H4 近失 15–22）＋邊非正／OOS 不穩＋成本×1.5。**唔**改閘／knob。

讀法：機制＝簽署量 s 與滯後 mid 回報之互相關 |ρ| 高潮後淡化；≠ UVAC 未簽署量自相關；≠ SVAC 簽署量自相關；≠ TSA 符號自相關；≠ 純回報自相關；≠ VAI／SVAI／STAI／TAI 均值吞吐；≠ OFI 比率；≠ Kyle 永久衝擊；≠ Amihud |r|/V；≠ RVOL。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。自相關三連（TSA→SVAC→UVAC）＋本互相關層皆 0／24。下一最短非同構＝**`trade-sign-return-crosscorr-htf`**（忽略量級，只用 σ=sign(s)×r）。

---

## 3）證據

- `research/evidence/thick_edge_signed_volume_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/signed_volume_return_crosscorr_htf_v1.py`／`signed_volume_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/signed-volume-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/240
- 手交 ts_hk：`2026-12-11 03:14:49`
