# 百倍所需厚邊搜尋 — signed-volume-autocorr-htf — 2026-12-10

整理時間：2026-12-11 03:15（香港時間 UTC+8）  
Tracker：**AC-319**（父 **AC-131**；上游 trade-sign-autocorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ TSA lag-1 autocorr of sign(s)**；**≠ STAI sum(sign(s))/W**；**≠ SVAI sum(s)/W**；**≠ VAI sum(V)/W**；**≠ TAI sum(trade_flag)/W**；**≠ SVP same-sign run**；**≠ OFI sum(s)/sum(V)**；**≠ 回報自相關**；**≠ TSK／TSS／TSD／TS**；**≠ LTS／SLTS／LTCS／SLTCS**；**≠ TD**；**≠ QD／QAR／TQR／QRI**；**≠ RVOL**；**≠ ITS／ICX／IAS／PTIS／TID**；**≠ Kyle／RHL／DR／QS／PIN／ES−RS／Amihud／VPIN／absorption／VDE／paused／假槓桿**；**≠ HIGHER_MOMENT_JUMP**。  
※ 族名鎖定 **`signed-volume-autocorr-htf`** — 簽署量滯後 1 自相關：SVAC=mean(s·s_lag)/mean(s²)（Lillo–Farmer C1/C0 on signed volume）；|ρ| 高潮後淡化 → SvacFade／With／Both。  
期望≠保證。

上游：trade-sign-autocorr-htf FAMILY_EXHAUSTED（0／24；有淡化但 n_is／邊牆）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `signed-volume-autocorr-htf`（SVAC：SVAC_WIN=24；VOL_FLOOR=1.0；lag-1 uncentered autocorr of signed volume s；|ρ|≥CLIMAX_MULT·mean 後淡化 → SvacFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`unsigned-volume-autocorr-htf`（未簽署量 V 滯後 1 自相關；≠ SVAC 簽署量自相關；≠ TSA 符號自相關；≠ STAI／SVAI／VAI／TAI；≠ OFI；≠ SVP；≠ TSK／TSS／TSD／TS；≠ LTS 族；≠ TD；≠ 報價時序；≠ 衝擊份額；≠ Kyle／VPIN）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／iso／高階矩回報／MEANREV_STAT／衝擊份額幾何／報價時序／成交等待／規模矩族／大單份額族／成交筆數到達率／未簽署量吞吐／簽署量吞吐／簽署筆到達率／成交符號自相關）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×16；`e_oos_nonpos`×18；`oos_keep`×6；`e_is_knife`×2；`is_ratio`×2。

近失：XAU H4 SvacFade／Both（n_is=28；e_is≈+0.256；e_oos≈+0.154；is_ratio≈1.66；oos_keep≈0.60 — 邊與穩定度過線，只卡樣本牆）；XAU H1 SvacFade／Both（n_is=93；e_is≈+0.230；e_oos≈+0.032；oos_keep≈0.138≪0.5 — 近牆＋OOS 衰減）；GBP H4 SvacWith（n_is=30；e_is≈−0.448；e_oos≈+0.422；is_ratio 負 — IS≪OOS）。

診斷（凍結 knob、唔改閘）：
- **機制有真實簽署量自相關＋淡化**：H1 climaxes≈798–884、fade_fires≈408–485；H4 climaxes≈188–218、fade_fires≈55–75（≠ TAI／VAI fade_fires=0）。
- SVAC 有界≈[−1,1]（EUR H1 mean≈−0.032、mean|ρ|≈0.212；XAU H1 mean≈−0.033、mean|ρ|≈0.202）；vs TSA H1 corr≈0.53–0.62、max|diff|≈0.7–1.1 — 量級加權令路徑與符號自相關可分。
- 失敗主因＝一日一單 → IS 樣本牆（全格 n_is＜100；H1 近牆 86–93）＋邊非正／OOS 不穩＋成本×1.5。**唔**改閘／knob 湊過閘。

讀法：機制＝「簽署量 s」lag-1 自相關 |ρ| 高潮後淡化；≠ TSA 符號自相關 mean(σ·σ_lag)/mean(σ²)；≠ STAI 簽署筆到達率 sum(sign(s))/W；≠ SVAI 簽署量吞吐 sum(s)/W；≠ VAI 未簽署 sum(V)/W；≠ TAI 純計數；≠ SVP 同號連跑長度；≠ OFI 有界比率 sum(s)/sum(V)；≠ 價格回報自相關；≠ SLTCS 大單淨筆份額；≠ TS／TSD／TSS／TSK；≠ LTS／LTCS／SLTS；≠ TD；≠ QD／QAR／TQR／QRI；≠ RVOL；≠ ITS／ICX／IAS／PTIS／TID；≠ Kyle／RHL／DR／QS／Amihud／VPIN；≠ HIGHER_MOMENT_JUMP。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。報價時序＋成交等待＋條件均值規模＋大單份額族＋規模矩族＋成交筆數到達率＋未簽署量吞吐＋簽署量吞吐＋簽署筆到達率＋成交符號自相關已耗盡；簽署量自相關層（SVAC）亦 0／24（有淡化樣本但仍 n_is 牆／邊非正／OOS 不穩）。下一最短非同構機制層＝**`unsigned-volume-autocorr-htf`**（未簽署量 V 滯後 1 自相關）。

---

## 3）證據

- `research/evidence/thick_edge_signed_volume_autocorr_htf_2026_12_10/`
- `lib/a6research/signed_volume_autocorr_htf_v1.py`／`signed_volume_autocorr_htf_strats_v1.py`
- 分支：`cursor/signed-volume-autocorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/238
- 手交 ts_hk：`2026-12-11 03:08:50`
