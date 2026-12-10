# 百倍所需厚邊搜尋 — signed-volume-arrival-intensity-htf — 2026-12-10

整理時間：2026-12-11 03:00（香港時間 UTC+8）  
Tracker：**AC-316**（父 **AC-131**；上游 volume-arrival-intensity 耗盡後最短下一層）  
誰做：本機工人 `bc-ab58204c-0a0b-534f-9e6c-d483ffd74208` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ VAI sum(V)/W**；**≠ TAI sum(trade_flag)/W**；**≠ OFI sum(s)/sum(V)**；**≠ TSK／TSS／TSD／TS**；**≠ LTS／SLTS／LTCS／SLTCS**；**≠ TD**；**≠ QD／QAR／TQR／QRI**；**≠ RVOL**；**≠ ITS／ICX／IAS／PTIS／TID**；**≠ Kyle／RHL／DR／QS／PIN／ES−RS／Amihud／VPIN／absorption／VDE／paused／假槓桿**；**≠ HIGHER_MOMENT_JUMP**。  
※ 族名鎖定 **`signed-volume-arrival-intensity-htf`** — 簽署量吞吐到達率：SVAI=sum(s)/W；|SVAI| 高潮後淡化 → SvaiFade／With／Both。  
期望≠保證。

上游：volume-arrival-intensity-htf FAMILY_EXHAUSTED（0／24；有量級但 fade_fires=0）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `signed-volume-arrival-intensity-htf`（SVAI：SVAI_WIN=24；VOL_FLOOR=1.0；sum(s)/W；|SVAI|≥CLIMAX_MULT·mean 後淡化 → SvaiFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`signed-trade-arrival-intensity-htf`（簽署筆數到達率 sum(sign(s))/W；≠ SVAI 簽署量吞吐；≠ VAI 未簽署吞吐；≠ TAI 未簽署計數；≠ OFI 比率；≠ TSK／TSS／TSD／TS；≠ LTS 族；≠ TD；≠ 報價時序；≠ 衝擊份額；≠ Kyle／VPIN）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／iso／高階矩回報／MEANREV_STAT／衝擊份額幾何／報價時序／成交等待／規模矩族／大單份額族／成交筆數到達率／未簽署量吞吐）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×16；`e_oos_nonpos`×20；`oos_keep`×5；`is_ratio`×4；`e_is_knife`×1。

近失：XAU H4 SvaiFade／Both（n_is=14；e_is≈+0.117；e_oos≈+1.02；is_ratio≈0.114≪0.6）；GBP H4 SvaiWith（n_is=19；e_is≈+0.033；e_oos≈+0.588）。H1 近 n_is 牆（EUR 93／GBP 87／XAU 75／XAG 72）但 e 多非正。

診斷（凍結 knob、唔改閘）：
- **機制已脫離 VAI 淡化死牆**：H1 climaxes≈909–955、fade_fires≈400–514；H4 climaxes≈151–205、fade_fires≈33–40（VAI 同期 fade_fires=0）。
- SVAI 有真實簽署量級（EUR H1 mean≈−26、mean|r|≈207；XAU H1 mean≈447、mean|r|≈1755）。
- 失敗主因＝一日一單 → IS 樣本牆（n_is≪100）＋成本×1.5 後邊多非正／OOS 不穩。**唔**改閘／knob 湊過閘。

讀法：機制＝「簽署成交量吞吐到達率」|rate| 高潮後淡化；≠ VAI 未簽署 sum(V)/W；≠ TAI 純計數；≠ OFI 有界比率 sum(s)/sum(V)；≠ SLTS 大單淨份額；≠ TS／TSD／TSS／TSK；≠ LTS／LTCS／SLTCS；≠ TD；≠ QD／QAR／TQR／QRI；≠ RVOL；≠ ITS／ICX／IAS／PTIS／TID；≠ Kyle／RHL／DR／QS／Amihud／VPIN；≠ HIGHER_MOMENT_JUMP。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。報價時序＋成交等待＋條件均值規模＋大單份額族＋規模矩族＋成交筆數到達率＋未簽署量吞吐已耗盡；簽署量吞吐層（SVAI）亦 0／24（有淡化樣本但仍 n_is 牆＋邊非正）。下一最短非同構機制層＝**`signed-trade-arrival-intensity-htf`**（簽署筆數到達率 sum(sign(s))/W）。

---

## 3）證據

- `research/evidence/thick_edge_signed_volume_arrival_intensity_htf_2026_12_10/`
- `lib/a6research/signed_volume_arrival_intensity_htf_v1.py`／`signed_volume_arrival_intensity_htf_strats_v1.py`
- 分支：`cursor/signed-volume-arrival-intensity-htf-4208`
- PR：https://github.com/a6cow1631/a6cow/pull/234
- 手交 ts_hk：`2026-12-11 02:57:54`
