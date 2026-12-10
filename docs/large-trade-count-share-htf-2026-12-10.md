# 百倍所需厚邊搜尋 — large-trade-count-share-htf — 2026-12-10

整理時間：2026-12-11 02:29（香港時間 UTC+8）  
Tracker：**AC-309**（父 **AC-131**；上游 signed-large-trade-share 耗盡、報價時序＋成交等待＋條件均值規模＋未簽署／簽署大單量份額層耗盡後最短下一層）  
誰做：本機工人 `bc-76a7d400-2ec4-5359-86de-97b670943a25` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ SLTS 簽署量淨份額**；**≠ LTS 未簽署量總份額**；**≠ TS 條件均值**；**≠ TD 成交等待**；**≠ QD／QAR／TQR／QRI**；**≠ ITS／ICX／IAS／PTIS／TID**；**≠ Kyle／RHL／DR／QS／PIN／ES−RS／Amihud／GH／MRR／HS／Gibbs／EDGE／ET／PS／FHT／AR／CS／Roll／VPIN／OFI／absorption／VDE／paused／假槓桿**。  
※ 族名鎖定 **`large-trade-count-share-htf`** — 大單**計數**份額：LTCS=n(large)/n(trades)；高潮後淡化 → LtcsFade／With／Both。  
期望≠保證。

上游：signed-large-trade-share-htf FAMILY_EXHAUSTED（0／24；抬升 0）；報價時序族 QRI→TQR→QAR→QD ＋成交等待 TD ＋條件均值 TS ＋未簽署量份額 LTS ＋簽署量淨份額 SLTS 耗盡 → 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `large-trade-count-share-htf`（LTCS：LTCS_WIN=24；VOL_FLOOR=1.0；LARGE_K=1.5；n(V≥k·μ)/n(trades)；≥CLIMAX_MULT·mean 後淡化 → LtcsFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`signed-large-trade-count-share-htf`（大單計數淨份額＝(n(large buy)−n(large sell))/n(trades)；≠ LTCS 未簽署計數份額；≠ SLTS 簽署量淨份額；≠ LTS 量總份額；≠ TS／TD；≠ QD／QAR／TQR／QRI；≠ 衝擊份額幾何；≠ Kyle／RHL／DR／QS／PIN／ES−RS／Amihud／VPIN／OFI）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／iso／高階矩／MEANREV_STAT／衝擊份額幾何／報價時序／成交等待／成交規模均值／未簽署／簽署大單量份額）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×20；`e_oos_nonpos`×21；`oos_keep`×4；`is_ratio`×2。

近失：EURUSD H1 LtcsWith（n_is=1；e_is=1.76；e_oos≈0.26 但仍 oos_keep≈0.15＜0.5）；XAG H1／H4 With 有正 e_is（≈0.28／1.75）但 n_is=12／6、e_oos=0。相對上游 LTS（多數 n_is=0）與 SLTS（H1 n_is≈59–74 仍撞樣本牆），本層計數份額淡化觸發更稀（多數符號 n_is≤12）→ 同樣樣本牆。**唔**改閘／knob 湊過閘。

讀法：機制＝「大單筆數佔總成交筆數份額」｜高潮後淡化；≠ LTS=sum(V｜large)/sum(V)（幾何斷言：一肥多細 → LTS≈1、LTCS≈1/n）；≠ SLTS 簽署量淨份額 ∈[-1,1]；≠ TS 條件 mean(V｜事件)；≠ TD 成交事件間等待；≠ QD／QAR／TQR／QRI；≠ OFI；≠ ITS／ICX／IAS／PTIS／TID；≠ Kyle λ；≠ RHL；≠ DR；≠ QS；≠ Amihud／VPIN。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。報價時序＋成交等待＋條件均值規模＋未簽署／簽署大單**量**份額已耗盡；大單**計數**份額層（LTCS）亦 0／24。下一最短非同構機制層＝**`signed-large-trade-count-share-htf`**（大單計數**淨／簽署**份額）。

---

## 3）證據

- `research/evidence/thick_edge_large_trade_count_share_htf_2026_12_10/`
- `lib/a6research/large_trade_count_share_htf_v1.py`／`large_trade_count_share_htf_strats_v1.py`
- 分支：`cursor/large-trade-count-share-htf-3a25`
- PR：https://github.com/a6cow1631/a6cow/pull/226
- 手交 ts_hk：`2026-12-11 02:28:56`
