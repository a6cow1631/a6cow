# 百倍所需厚邊搜尋 — abdi-ranaldo-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 07:42（香港時間 UTC+8）  
Tracker：**AC-399**（父 **AC-131**；上游 ARRC 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ ARRC**；**≠ CSRC／CSARC**；**≠ PSRC／PSARC**；**≠ AMIHUDARC／AMIHUDRC**；**≠ ESRC／RSRC／QRSRC／ESRSARC／ESRSRC**；**≠ Amihud／PS／CS／AR climax**；**≠ KLRC／KLARC**；**≠ LTS／SLTS／LTCS／SLTCS×{r,|r|}**；**≠ TSD／TSS／TSK**；**≠ paused／假槓桿**。ARRC 已耗盡。  
※ 族名鎖定 **`abdi-ranaldo-abs-return-crosscorr-htf`** — Abdi–Ranaldo（2017）中價相對高低有效價差 S（AR_PAIR=2）與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → ArarcFade／With／Both。  
期望≠保證。

上游：abdi-ranaldo-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；AR S×r 完）→ 可宣稱維持 PTISRC ≈0.2782%/日 → 本層。

---

## 一句

**族 `abdi-ranaldo-abs-return-crosscorr-htf`（ARARC：ARARC_WIN=24；AR_PAIR=2；lag-1 centered cross-corr of Abdi–Ranaldo S × abs mid |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → ArarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ AR S×{r,|r|} 格完。下一＝`fht-return-crosscorr-htf`（FHT zero-return spread × r；≠ ARARC／ARRC；≠ CSRC／CSARC；≠ PSRC／PSARC；≠ AMIHUDARC／AMIHUDRC；≠ ESRC／RSRC／QRSRC；≠ Amihud／PS／CS／AR／FHT climax；≠ KLRC／KLARC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 ARRC／CSRC／CSARC／PSRC／PSARC／AMIHUDRC／AMIHUDARC／ESRC／RSRC／QRSRC／Amihud／PS／CS／AR climax／TSD／TSS／TSK／LARGE_TRADE_SHARE／KYLE_OFI／到達／量符號／報價修訂等同構 PAUSE；≠ 假槓桿）。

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

失敗標籤：`n_is`×24；`e_is_nonpos`×20；`e_oos_nonpos`×17；`is_ratio`×5；`oos_keep`×2。

近失：`XAUUSD-ARARCHTF-H4-ArarcFade`（n_is=21；e_is≈+0.287；e_oos≈+0.425；is_ratio≈0.675；oos_keep≈1.48）— **僅**樣本牆；其餘閘已過；**唔**放寬。  
次近：`XAUUSD-H4-ArarcBoth`（同數）；`XAUUSD-H1-ArarcWith`（n_is=86；e_oos 非正）。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；AR S×|r| 互相關可合成；≠ ARRC；≠ CSARC；≠ AMIHUDARC；≠ AR climax；≠ ESRC；≠ KLARC）。
- 全格 n_is＜100；H4 正 edge 卡樣本牆。**唔**改閘／knob。

讀法：機制＝Abdi–Ranaldo 中價相對高低有效價差與滯後絕對 mid 回報互相關；≠ ARRC（有號 r）、≠ AR 水平高潮、≠ CSARC。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。AR×|r| 幾何成立但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。AR S×{r,|r|} 格耗盡。下一最短未暫停非同構＝**`fht-return-crosscorr-htf`**（FHT × r）。

---

## 3）證據

- `research/evidence/thick_edge_abdi_ranaldo_abs_return_crosscorr_htf_2026_12_10/`
- summary sha256：`d45aca6e9253b2cc4ee230d965d620f25e982a41fba46a3a81c021d9b7d52795`
- handoff sha256：`1c914366c8da071d1f4fa4c28022c9ab105f2768aa216c38d71dab406fcafc3d`
- `lib/a6research/abdi_ranaldo_abs_return_crosscorr_htf_v1.py`／`abdi_ranaldo_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/abdi-ranaldo-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/318 （stack on #317）
- 手交 ts_hk：`2026-12-11 07:42:00`
- PAUSE：`ABDI_RANALDO_ABS_RETURN_CROSSCORR_PAUSE`
