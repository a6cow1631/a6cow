# 百倍所需厚邊搜尋 — effective-tick-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 07:57（香港時間 UTC+8）  
Tracker：**AC-405**（父 **AC-131**；上游 ETRC 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ ETRC**；**≠ ROLRC／ROLARC**；**≠ FHTRC／FHTARC**；**≠ ARRC／ARARC**；**≠ CSRC／CSARC**；**≠ PSRC／PSARC**；**≠ AMIHUDARC／AMIHUDRC**；**≠ ESRC／RSRC／QRSRC／ESRSARC／ESRSRC**；**≠ Roll／ET／Amihud／PS／CS／AR／FHT climax**；**≠ KLRC／KLARC**；**≠ LTS／SLTS／LTCS／SLTCS×{r,|r|}**；**≠ TSD／TSS／TSK**；**≠ paused／假槓桿**。ETRC 已耗盡。  
※ 族名鎖定 **`effective-tick-abs-return-crosscorr-htf`** — Holden（2009）Effective Tick 價位聚類有效價差 S（ET_WIN=24；TICK_LOOK=96）與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → EtarcFade／With／Both。  
期望≠保證。

上游：effective-tick-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；ET S×r 完）→ 可宣稱維持 PTISRC ≈0.2782%/日 → 本層。

---

## 一句

**族 `effective-tick-abs-return-crosscorr-htf`（ETARC：ETARC_WIN=24；ET_WIN=24；TICK_LOOK=96；lag-1 centered cross-corr of Effective Tick S × abs mid |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → EtarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ ET S×{r,|r|} 格完。下一＝`holden-edge-return-crosscorr-htf`（Holden EDGE × r；≠ ETARC／ETRC；≠ ROLRC／ROLARC；≠ FHTRC／FHTARC；≠ ARRC／ARARC；≠ CSRC／CSARC；≠ PSRC／PSARC；≠ AMIHUDARC／AMIHUDRC；≠ ESRC／RSRC／QRSRC；≠ Roll／ET／EDGE／Amihud／PS／CS／AR／FHT climax）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 ETRC／ROLRC／ROLARC／FHTRC／FHTARC／ARRC／ARARC／CSRC／CSARC／PSRC／PSARC／AMIHUDRC／AMIHUDARC／ESRC／RSRC／QRSRC／Roll／ET／Amihud／PS／CS／AR／FHT climax／TSD／TSS／TSK／LARGE_TRADE_SHARE／KYLE_OFI／到達／量符號／報價修訂等同構 PAUSE；≠ 假槓桿）。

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

失敗標籤：`n_is`×24；`e_is_nonpos`×19；`e_oos_nonpos`×16；`is_ratio`×6；`oos_keep`×2。

近失：`XAUUSD-ETARCHTF-H4-EtarcFade`（n_is=16；e_is≈+0.280；e_oos≈+0.209；is_ratio≈1.34；oos_keep≈0.745）— **僅**樣本牆；其餘閘已過；**唔**放寬。  
同構：`XAUUSD-H4-EtarcBoth`（同數）；次近：`XAUUSD-H1-EtarcWith`（n_is=85；e_is／e_oos 雙正；is_ratio牆）。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；ET S×|r| 互相關可合成；≠ ETRC；≠ ROLARC；≠ ET climax；≠ AMIHUDARC；≠ FHTARC；≠ CSARC；≠ KLARC）。
- 全格 n_is＜100；H4 雙正邊卡樣本牆。**唔**改閘／knob。

讀法：機制＝Effective Tick 價位聚類有效價差與滯後絕對 mid 回報互相關；≠ ETRC（有號 r）、≠ ET 水平高潮、≠ ROLARC。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。ET×|r| 幾何成立但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。ET S×{r,|r|} 格耗盡。下一最短未暫停非同構＝**`holden-edge-return-crosscorr-htf`**（Holden EDGE × r）。

---

## 3）證據

- `research/evidence/thick_edge_effective_tick_abs_return_crosscorr_htf_2026_12_10/`
- summary sha256：`316b9ce6cefd16a691ec4220eafedf86eeeca256c87322c0e99782aa4b961d29`
- handoff sha256：`cff49f4f7902011a71338d62440444d52c2919f65596322ebaf483f17185054c`
- `lib/a6research/effective_tick_abs_return_crosscorr_htf_v1.py`／`effective_tick_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/effective-tick-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/324（stack on #323）
- 手交 ts_hk：`2026-12-11 07:57:06`
- PAUSE：`EFFECTIVE_TICK_ABS_RETURN_CROSSCORR_PAUSE`
