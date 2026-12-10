# 百倍所需厚邊搜尋 — unsigned-volume-autocorr-htf — 2026-12-10

整理時間：2026-12-11 03:20（香港時間 UTC+8）  
Tracker：**AC-320**（父 **AC-131**；上游 signed-volume-autocorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ SVAC lag-1 autocorr of signed s**；**≠ TSA lag-1 autocorr of sign(s)**；**≠ STAI sum(sign(s))/W**；**≠ SVAI sum(s)/W**；**≠ VAI sum(V)/W**；**≠ TAI sum(trade_flag)/W**；**≠ SVP same-sign run**；**≠ OFI sum(s)/sum(V)**；**≠ 回報自相關**；**≠ RVOL**；**≠ TSK／TSS／TSD／TS**；**≠ LTS 族**；**≠ TD**；**≠ QD／QAR／TQR／QRI**；**≠ ITS／ICX／IAS／PTIS／TID**；**≠ Kyle／RHL／DR／QS／PIN／Amihud／VPIN／paused／假槓桿**；**≠ HIGHER_MOMENT_JUMP**。  
※ 族名鎖定 **`unsigned-volume-autocorr-htf`** — 未簽署量滯後 1 **中心化**自相關：UVAC=mean((V−μ)(V_lag−μ))/mean((V−μ)²)；|ρ| 高潮後淡化 → UvacFade／With／Both。（V≥0 令非中心 C1/C0 恆≥0，故用中心化；≠ SVAC 對簽署量用非中心。）  
期望≠保證。

上游：signed-volume-autocorr-htf FAMILY_EXHAUSTED（0／24；有淡化但 n_is／邊牆）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `unsigned-volume-autocorr-htf`（UVAC：UVAC_WIN=24；VOL_FLOOR=1.0；centered lag-1 autocorr of unsigned V；|ρ|≥CLIMAX_MULT·mean 後淡化 → UvacFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`signed-volume-return-crosscorr-htf`（簽署量 s 與 mid 回報 lag-1 互相關；≠ UVAC／SVAC／TSA 自相關；≠ 回報自相關；≠ VAI／SVAI／Amihud／Kyle／OFI）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／iso／高階矩／MEANREV_STAT／衝擊份額／報價時序／成交等待／規模矩／大單份額／到達率族／符號自相關／簽署量自相關）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×18；`e_oos_nonpos`×21；`oos_keep`×5；`is_ratio`×2。

近失：XAU H4 UvacWith（n_is=26；e_is≈+0.246；e_oos≈+0.179；oos_keep≈0.726 — 邊與穩定度過線，只卡樣本牆）；XAG H4 UvacWith（n_is=31；e_is≈+0.424；e_oos≈−0.190）；H1 全格 n_is 極低（金屬 With 只得 4）。

診斷（凍結 knob、唔改閘）：
- **機制有真實量叢集自相關**：H1 mean ρ≈0.58–0.71（量持續）；vs SVAC H1 corr≈−0.04–0.05（近正交）— 符號盲 vs 簽署量可分。
- 淡化稀少於 FX H1（fade_fires≈0–10）／較豐於金屬 H4（≈73–82）；高潮存在但一日一單仍困樣本牆。
- 失敗主因＝n_is≪100（全格；H4 近 26–31）＋邊非正／OOS 不穩＋成本×1.5。**唔**改閘／knob。

讀法：機制＝「未簽署量 V」centered lag-1 自相關 |ρ| 高潮後淡化；≠ SVAC 簽署量非中心自相關；≠ TSA 符號自相關；≠ VAI 吞吐 sum(V)/W；≠ RVOL 單 bar 推力；≠ 回報自相關；≠ OFI／STAI／SVAI／TAI；≠ SVP 連跑；≠ 規模矩／大單份額／報價時序／衝擊份額／Kyle／VPIN。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。訂單流自相關支線（符號→簽署量→未簽署量）三連 0／24；下一最短非同構＝**`signed-volume-return-crosscorr-htf`**（s 與 mid 回報 lag-1 互相關）。

---

## 3）證據

- `research/evidence/thick_edge_unsigned_volume_autocorr_htf_2026_12_10/`
- `lib/a6research/unsigned_volume_autocorr_htf_v1.py`／`unsigned_volume_autocorr_htf_strats_v1.py`
- 分支：`cursor/unsigned-volume-autocorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/239
- 手交 ts_hk：`2026-12-11 03:12:37`
