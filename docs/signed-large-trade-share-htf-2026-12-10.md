# 百倍所需厚邊搜尋 — signed-large-trade-share-htf — 2026-12-10

整理時間：2026-12-11 02:26（香港時間 UTC+8）  
Tracker：**AC-308**（父 **AC-131**；上游 large-trade-share 耗盡、報價時序＋成交等待＋條件均值規模＋未簽署大單總份額層耗盡後最短下一層）  
誰做：本機工人 `bc-db13ef1c-121c-5f97-b360-1e9235516266` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ 未簽署 LTS 總份額**；**≠ TS 條件均值**；**≠ TD 成交等待**；**≠ QD／QAR／TQR／QRI**；**≠ ITS／ICX／IAS／PTIS／TID**；**≠ Kyle／RHL／DR／QS／PIN／ES−RS／Amihud／GH／MRR／HS／Gibbs／EDGE／ET／PS／FHT／AR／CS／Roll／VPIN／OFI／absorption／VDE／paused／假槓桿**。  
※ 族名鎖定 **`signed-large-trade-share-htf`** — 大單淨份額：SLTS=sum(signed_V｜V≥LARGE_K·滾動 mean size)/sum(V)＝(buy−sell) large V／total；高潮用 |SLTS| 後淡化 → SltsFade／With／Both。  
期望≠保證。

上游：large-trade-share-htf FAMILY_EXHAUSTED（0／24；抬升 0）；報價時序族 QRI→TQR→QAR→QD ＋成交等待 TD ＋條件均值 TS ＋未簽署大單總份額 LTS 耗盡 → 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `signed-large-trade-share-htf`（SLTS：SLTS_WIN=24；VOL_FLOOR=1.0；LARGE_K=1.5；sum(signed_V｜V≥k·μ)/sum(V)；|SLTS|≥CLIMAX_MULT·mean 後淡化 → SltsFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`large-trade-count-share-htf`（大單計數份額＝n(large)/n(trades)；≠ SLTS 簽署量淨份額；≠ LTS 未簽署量總份額；≠ TS／TD；≠ QD／QAR／TQR／QRI；≠ 衝擊份額幾何；≠ Kyle／RHL／DR／QS／PIN／ES−RS／Amihud／VPIN／OFI）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／iso／高階矩／MEANREV_STAT／衝擊份額幾何／報價時序／成交等待／成交規模均值／未簽署大單總份額）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×17；`e_oos_nonpos`×20；`oos_keep`×7；`is_ratio`×4。

近失：XAUUSD H1 SltsWith（n_is=73；e_is≈0.154＞0 但仍＜HARD_N_IS=100；e_oos＜0）；XAG／XAU H4 Fade／Both 有正 e_is（≈0.09–0.21）但 n_is≈26–27、e_oos 深負。相對上游 LTS（多數 n_is=0／極稀），本層簽署淨份額有較多淡化觸發（H1 n_is≈59–74），但仍撞樣本牆＋邊號不穩。**唔**改閘／knob 湊過閘。

讀法：機制＝「大單簽署淨成交量佔總量份額」｜高潮後淡化；≠ 未簽署 LTS=sum(V｜large)/sum(V)（幾何斷言：對稱大單買賣 → LTS 高、|SLTS|≈0）；≠ TS 條件 mean(V｜事件)；≠ TD 成交事件間等待；≠ QD／QAR／TQR／QRI；≠ OFI 全列印簽署比（幾何斷言：大量中細買＋稀有大賣 → OFI＞0、SLTS＜0）；≠ ITS／ICX／IAS／PTIS／TID；≠ Kyle λ；≠ RHL；≠ DR；≠ QS；≠ Amihud／VPIN。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。報價時序＋成交等待＋條件均值規模＋未簽署大單總份額已耗盡；大單**淨／簽署**份額層（SLTS）亦 0／24。下一最短非同構機制層＝**`large-trade-count-share-htf`**（大單**計數**份額）。

---

## 3）證據

- `research/evidence/thick_edge_signed_large_trade_share_htf_2026_12_10/`
- `lib/a6research/signed_large_trade_share_htf_v1.py`／`signed_large_trade_share_htf_strats_v1.py`
- 分支：`cursor/signed-large-trade-share-htf-6266`
- PR：https://github.com/a6cow1631/a6cow/pull/224
- 手交 ts_hk：`2026-12-11 02:25:23`
