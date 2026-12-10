# 百倍所需厚邊搜尋 — large-trade-share-htf — 2026-12-10

整理時間：2026-12-11 02:22（香港時間 UTC+8）  
Tracker：**AC-307**（父 **AC-131**；上游 trade-size 耗盡、報價時序＋成交等待＋條件均值規模層耗盡後最短下一層）  
誰做：本機工人 `bc-9c69a6d4-26ce-5143-8330-6fcda0319f77` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ TS 條件均值**；**≠ TD 成交等待**；**≠ QD 修訂間等待**；**≠ QAR 計數到達率**；**≠ TQR 成交／修訂混比**；**≠ QRI |Δmid|/mid 強度**；**≠ ITS 短／長 π 差**；**≠ ICX π-對-規模曲率**；**≠ IAS 買賣不對稱**；**≠ PTIS 單視界水平份額**；**≠ TID 臨時 mid HL**；**≠ Kyle 線性 λ**；**≠ RHL HL-range 恢復**；**≠ DR 量回補 HL**；**≠ quote-slope 水平 λ**；**≠ PIN／ES−RS／Amihud／GH／MRR／HS／Gibbs／EDGE／ET／PS／FHT／AR／CS／Roll／VPIN／OFI／absorption／VDE／paused／假槓桿**。  
※ 族名鎖定 **`large-trade-share-htf`** — 大單份額：LTS=sum(V｜V≥LARGE_K·滾動 mean size)/sum(V)；高潮後淡化 → LtsFade／With／Both。  
期望≠保證。

上游：trade-size-htf FAMILY_EXHAUSTED（0／24；抬升 0）；報價時序族 QRI→TQR→QAR→QD ＋成交等待 TD ＋條件均值 TS 耗盡 → 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `large-trade-share-htf`（LTS：LTS_WIN=24；VOL_FLOOR=1.0；LARGE_K=1.5；sum(V｜V≥k·μ)/sum(V)；≥CLIMAX_MULT·mean 後淡化 → LtsFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`signed-large-trade-share-htf`（大單淨份額＝(buy−sell) large V／total；≠ 未簽署 LTS 總份額；≠ TS 條件均值；≠ TD 等待；≠ QD／QAR／TQR／QRI；≠ ITS／ICX／IAS／PTIS／TID／Kyle／RHL／DR／QS；≠ PIN／ES−RS／Amihud／VPIN／OFI）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／iso／高階矩／MEANREV_STAT／衝擊份額幾何／報價時序／成交等待／成交規模均值）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×22；`e_oos_nonpos`×24；`e_is_knife`×1；`oos_keep`×2。

近失：XAGUSD H1／H4 LtsWith 有極稀樣本（n_is=12／4；H1 e_is≈0.028 knife；H4 e_is≈1.07 但 n_is=4、e_oos=0）。其餘符號多數 n_is=0。診斷（凍結 knob、唔改閘）：HTF 上 LTS 份額均值≈0.24–0.33；p95 ratio≈1.24–1.63（多數遠低於 CLIMAX_MULT=2）；EUR／XAU／GBP fade_fires=0；XAG H1 climaxes=216／fade_fires=40 仍遠低於 HARD_N_IS=100 → 淡化鏈樣本牆。**唔**改閘／knob 湊過閘。

讀法：機制＝「大單成交量佔總量份額」高潮後淡化；≠ TS 條件 mean(V｜事件)（幾何斷言：均勻量 LTS≈0、TS≈μ；交錯量 LTS∈[0,1]、TS 絕對尺度）；≠ TD 成交事件間等待；≠ QD mid 修訂間等待；≠ QAR sum(rev_flag)/W；≠ TQR sum(V)/n_rev；≠ QRI 條件 mean(|Δmid|/mid)；≠ ITS／ICX／IAS／PTIS／TID；≠ Kyle λ；≠ RHL；≠ DR；≠ QS；≠ OFI／Amihud／VPIN。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。報價時序＋成交等待＋條件均值規模已耗盡；大單**總**份額層（LTS）亦 0／24。下一最短非同構機制層＝**`signed-large-trade-share-htf`**（大單淨／簽署份額）。

---

## 3）證據

- `research/evidence/thick_edge_large_trade_share_htf_2026_12_10/`
- `lib/a6research/large_trade_share_htf_v1.py`／`large_trade_share_htf_strats_v1.py`
- 分支：`cursor/large-trade-share-htf-9f77`
- PR：https://github.com/a6cow1631/a6cow/pull/223
- 手交 ts_hk：`2026-12-11 02:21:24`
