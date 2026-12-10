# 百倍所需厚邊搜尋 — signed-trade-arrival-intensity-htf — 2026-12-10

整理時間：2026-12-11 03:05（香港時間 UTC+8）  
Tracker：**AC-317**（父 **AC-131**；上游 signed-volume-arrival-intensity 耗盡後最短下一層）  
誰做：本機工人 `bc-559be345-f93d-5e7a-aa25-a33017ea8422` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ SVAI sum(s)/W**；**≠ VAI sum(V)/W**；**≠ TAI sum(trade_flag)/W**；**≠ OFI sum(s)/sum(V)**；**≠ TSK／TSS／TSD／TS**；**≠ LTS／SLTS／LTCS／SLTCS**；**≠ TD**；**≠ QD／QAR／TQR／QRI**；**≠ RVOL**；**≠ ITS／ICX／IAS／PTIS／TID**；**≠ Kyle／RHL／DR／QS／PIN／ES−RS／Amihud／VPIN／absorption／VDE／paused／假槓桿**；**≠ HIGHER_MOMENT_JUMP**。  
※ 族名鎖定 **`signed-trade-arrival-intensity-htf`** — 簽署筆數到達率：STAI=sum(sign(s))/W；|STAI| 高潮後淡化 → StaiFade／With／Both。  
期望≠保證。

上游：signed-volume-arrival-intensity-htf FAMILY_EXHAUSTED（0／24；有淡化但 n_is≪100＋邊非正）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `signed-trade-arrival-intensity-htf`（STAI：STAI_WIN=24；VOL_FLOOR=1.0；sum(sign(s))/W；|STAI|≥CLIMAX_MULT·mean 後淡化 → StaiFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`trade-sign-autocorr-htf`（sign(s) 滯後 1 自相關；≠ STAI 簽署筆到達率；≠ SVAI 簽署量吞吐；≠ VAI 未簽署吞吐；≠ TAI 未簽署計數；≠ OFI 比率；≠ TSK／TSS／TSD／TS；≠ LTS 族；≠ TD；≠ 報價時序；≠ 衝擊份額；≠ Kyle／VPIN）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／iso／高階矩回報／MEANREV_STAT／衝擊份額幾何／報價時序／成交等待／規模矩族／大單份額族／成交筆數到達率／未簽署量吞吐／簽署量吞吐）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×18；`e_is_nonpos`×18；`e_oos_nonpos`×19；`oos_keep`×4；`is_ratio`×1。

近失：XAU H4 StaiFade／Both（n_is=18；e_is≈+0.617；e_oos≈+0.423；is_ratio≈1.46；oos_keep≈0.68 — 只差 n_is）；XAU H1 StaiFade／Both（n_is=83；e_is≈+0.151；e_oos≈+0.022；oos_keep≈0.146≪0.5）。EUR／GBP H1 清 n_is≥100（101／103）但 e 全非正。

診斷（凍結 knob、唔改閘）：
- **機制有真實簽署筆到達率＋淡化**：H1 climaxes≈1046–1093、fade_fires≈347–457；H4 climaxes≈222–260、fade_fires≈46–76（≠ TAI／VAI fade_fires=0）。
- STAI 有界≈[−1,1]（EUR H1 mean≈−0.011、mean|r|≈0.144；XAU H1 mean≈+0.034、mean|r|≈0.167）— ≠ SVAI 無界量級。
- 失敗主因＝一日一單 → IS 樣本牆（H4 n_is≪100；H1 近／過牆但邊非正／OOS 不穩）＋成本×1.5。**唔**改閘／knob 湊過閘。

讀法：機制＝「簽署成交筆數到達率」|rate| 高潮後淡化；≠ SVAI 簽署量吞吐 sum(s)/W；≠ VAI 未簽署 sum(V)/W；≠ TAI 純計數；≠ OFI 有界比率 sum(s)/sum(V)；≠ SLTCS 大單淨筆份額；≠ TS／TSD／TSS／TSK；≠ LTS／LTCS／SLTS；≠ TD；≠ QD／QAR／TQR／QRI；≠ RVOL；≠ ITS／ICX／IAS／PTIS／TID；≠ Kyle／RHL／DR／QS／Amihud／VPIN；≠ HIGHER_MOMENT_JUMP。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。報價時序＋成交等待＋條件均值規模＋大單份額族＋規模矩族＋成交筆數到達率＋未簽署量吞吐＋簽署量吞吐已耗盡；簽署筆到達率層（STAI）亦 0／24（有淡化樣本但仍 n_is 牆／邊非正／OOS 不穩）。下一最短非同構機制層＝**`trade-sign-autocorr-htf`**（sign(s) 滯後 1 自相關）。

---

## 3）證據

- `research/evidence/thick_edge_signed_trade_arrival_intensity_htf_2026_12_10/`
- `lib/a6research/signed_trade_arrival_intensity_htf_v1.py`／`signed_trade_arrival_intensity_htf_strats_v1.py`
- 分支：`cursor/signed-trade-arrival-intensity-htf-8422`
- PR：https://github.com/a6cow1631/a6cow/pull/235
- 手交 ts_hk：`2026-12-11 03:01:43`
