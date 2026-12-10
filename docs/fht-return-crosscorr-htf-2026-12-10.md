# 百倍所需厚邊搜尋 — fht-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 07:44（香港時間 UTC+8）  
Tracker：**AC-400**（父 **AC-131**；上游 AR S×{r,|r|} 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ ARRC／ARARC**；**≠ CSRC／CSARC**；**≠ PSRC／PSARC**；**≠ AMIHUDARC／AMIHUDRC**；**≠ ESRC／RSRC／QRSRC／ESRSARC／ESRSRC**；**≠ Amihud／PS／CS／AR／FHT climax**；**≠ KLRC／KLARC**；**≠ LTS／SLTS／LTCS／SLTCS×{r,|r|}**；**≠ TSD／TSS／TSK**；**≠ paused／假槓桿**。AR S×{r,|r|} 已耗盡。  
※ 族名鎖定 **`fht-return-crosscorr-htf`** — Fong–Holden–Trzcinka（2017）零報酬潛在價差 S（FHT_WIN=12）與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → FhtrcFade／With／Both。  
期望≠保證。

上游：abdi-ranaldo-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；AR S×|r| 完；AR S×{r,|r|} 格耗盡）→ 可宣稱維持 PTISRC ≈0.2782%/日 → 本層。

---

## 一句

**族 `fht-return-crosscorr-htf`（FHTRC：FHTRC_WIN=24；FHT_WIN=12；lag-1 centered cross-corr of FHT zero-return S × signed mid r；|ρ|≥CLIMAX_MULT·mean 後淡化 → FhtrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`fht-abs-return-crosscorr-htf`（FHT S × |r|；≠ FHTRC；≠ ARRC／ARARC；≠ CSRC／CSARC；≠ PSRC／PSARC；≠ AMIHUDARC／AMIHUDRC；≠ ESRC／RSRC／QRSRC；≠ Amihud／PS／CS／AR／FHT climax）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 ARRC／ARARC／CSRC／CSARC／PSRC／PSARC／AMIHUDRC／AMIHUDARC／ESRC／RSRC／QRSRC／Amihud／PS／CS／AR／FHT climax／TSD／TSS／TSK／LARGE_TRADE_SHARE／KYLE_OFI／到達／量符號／報價修訂等同構 PAUSE；≠ 假槓桿）。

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

失敗標籤：`n_is`×24；`e_oos_nonpos`×23；`e_is_nonpos`×15；`oos_keep`×9；`is_ratio`×1。

近失：`EURUSD-FHTRCHTF-H1-FhtrcFade`（n_is=60；e_is≈+0.070；e_oos≈−0.588）— 樣本牆＋OOS 非正；**唔**放寬。  
次近：`EURUSD-H1-FhtrcBoth`（同數）；`XAGUSD-H1-FhtrcFade`（n_is=18；e_oos 非正）。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；FHT S×r 互相關可合成；≠ ARRC；≠ CSRC；≠ ESRC；≠ FHT climax；≠ AMIHUDRC；≠ KLRC）。
- 全格 n_is＜100；多數 e_oos 非正。**唔**改閘／knob。

讀法：機制＝FHT 零報酬潛在價差與滯後有號 mid 回報互相關；≠ ARRC、≠ FHT 水平高潮、≠ ESRC。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。FHT×r 幾何成立但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。下一最短未暫停非同構＝**`fht-abs-return-crosscorr-htf`**（FHT S × |r|）。

---

## 3）證據

- `research/evidence/thick_edge_fht_return_crosscorr_htf_2026_12_10/`
- summary sha256：`120161b2f07ebbc0842ed1988a143d12682d5756ad8bddfbe3c24a8866b51e76`
- handoff sha256：`e118d1b6ee463a4dea6ddcdeb34e017d29d17a5404378ff6c847209b1d8eb920`
- `lib/a6research/fht_return_crosscorr_htf_v1.py`／`fht_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/fht-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/319 （stack on #318）
- 手交 ts_hk：`2026-12-11 07:44:09`
- PAUSE：`FHT_RETURN_CROSSCORR_PAUSE`
