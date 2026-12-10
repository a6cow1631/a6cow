# 百倍所需厚邊搜尋 — fht-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 07:46（香港時間 UTC+8）  
Tracker：**AC-401**（父 **AC-131**；上游 FHTRC 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ FHTRC**；**≠ ARRC／ARARC**；**≠ CSRC／CSARC**；**≠ PSRC／PSARC**；**≠ AMIHUDARC／AMIHUDRC**；**≠ ESRC／RSRC／QRSRC／ESRSARC／ESRSRC**；**≠ Amihud／PS／CS／AR／FHT climax**；**≠ KLRC／KLARC**；**≠ LTS／SLTS／LTCS／SLTCS×{r,|r|}**；**≠ TSD／TSS／TSK**；**≠ paused／假槓桿**。FHTRC 已耗盡。  
※ 族名鎖定 **`fht-abs-return-crosscorr-htf`** — Fong–Holden–Trzcinka（2017）零報酬潛在價差 S（FHT_WIN=12）與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → FhtarcFade／With／Both。  
期望≠保證。

上游：fht-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；FHT S×r 完）→ 可宣稱維持 PTISRC ≈0.2782%/日 → 本層。

---

## 一句

**族 `fht-abs-return-crosscorr-htf`（FHTARC：FHTARC_WIN=24；FHT_WIN=12；lag-1 centered cross-corr of FHT zero-return S × abs mid |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → FhtarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ FHT S×{r,|r|} 格完。下一＝`roll-return-crosscorr-htf`（Roll effective spread × r；≠ FHTARC／FHTRC；≠ ARRC／ARARC；≠ CSRC／CSARC；≠ PSRC／PSARC；≠ AMIHUDARC／AMIHUDRC；≠ ESRC／RSRC／QRSRC；≠ Amihud／PS／CS／AR／FHT／Roll climax）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 FHTRC／ARRC／ARARC／CSRC／CSARC／PSRC／PSARC／AMIHUDRC／AMIHUDARC／ESRC／RSRC／QRSRC／Amihud／PS／CS／AR／FHT climax／TSD／TSS／TSK／LARGE_TRADE_SHARE／KYLE_OFI／到達／量符號／報價修訂等同構 PAUSE；≠ 假槓桿）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 本族袖疊加 | **無**（抬升 0；ortho≈0.2565%/日） |
| 最佳 solo 過閘 | **無** |
| 可宣稱主測 | **≈0.2782%/日**（維持 PTISRC） |
| 相對 0.61% | **差 ≈2.20×** |

失敗標籤：`n_is`×24；`e_oos_nonpos`×20；`e_is_nonpos`×18；`oos_keep`×4。

近失：`GBPUSD-FHTARCHTF-H4-FhtarcWith`（n_is=6；e_is≈+0.268；e_oos≈+0.268；is_ratio≈1.0；oos_keep≈1.0）— **僅**樣本牆；其餘閘已過；**唔**放寬。  
次近：`EURUSD-H4-FhtarcWith`（n_is=8；e_is≈+0.530；e_oos≈+0.278；is_ratio≈1.91；oos_keep≈0.525）— 僅樣本牆；`GBPUSD-H4-FhtarcFade`（n_is=6；oos_keep≈0.494）。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；FHT S×|r| 互相關可合成；≠ FHTRC；≠ ARARC；≠ AMIHUDARC；≠ FHT climax；≠ CSARC；≠ KLARC）。
- 全格 n_is＜100；H4 正 edge 卡樣本牆。**唔**改閘／knob。

讀法：機制＝FHT 零報酬潛在價差與滯後絕對 mid 回報互相關；≠ FHTRC（有號 r）、≠ FHT 水平高潮、≠ ARARC。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。FHT×|r| 幾何成立但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。FHT S×{r,|r|} 格耗盡。下一最短未暫停非同構＝**`roll-return-crosscorr-htf`**（Roll × r）。

---

## 3）證據

- `research/evidence/thick_edge_fht_abs_return_crosscorr_htf_2026_12_10/`
- summary sha256：`481a5f6625f2721d37b7e5191738afad878a9d1c31ba01d46ba62dfa4f7164e4`
- handoff sha256：`5006715c24307e3f0fb618414a8423dcceff835800fa334ae6833e2cf993109b`
- `lib/a6research/fht_abs_return_crosscorr_htf_v1.py`／`fht_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/fht-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/320（stack on #319）
- 手交 ts_hk：`2026-12-11 07:46:06`
- PAUSE：`FHT_ABS_RETURN_CROSSCORR_PAUSE`
