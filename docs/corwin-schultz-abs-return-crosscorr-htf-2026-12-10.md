# 百倍所需厚邊搜尋 — corwin-schultz-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 07:37（香港時間 UTC+8）  
Tracker：**AC-397**（父 **AC-131**；上游 CSRC 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ CSRC**；**≠ PSRC／PSARC**；**≠ AMIHUDARC／AMIHUDRC**；**≠ ESRC／RSRC／QRSRC／ESRSARC／ESRSRC**；**≠ Amihud／PS／CS climax**；**≠ KLRC／KLARC**；**≠ LTS／SLTS／LTCS／SLTCS×{r,|r|}**；**≠ TSD／TSS／TSK**；**≠ paused／假槓桿**。CSRC 已耗盡。  
※ 族名鎖定 **`corwin-schultz-abs-return-crosscorr-htf`** — Corwin–Schultz（2012）兩 bar HL 有效價差 S（CS_PAIR=2）與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → CsarcFade／With／Both。  
期望≠保證。

上游：corwin-schultz-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；CS S×r 完）→ 可宣稱維持 PTISRC ≈0.2782%/日 → 本層。

---

## 一句

**族 `corwin-schultz-abs-return-crosscorr-htf`（CSARC：CSARC_WIN=24；CS_PAIR=2；lag-1 centered cross-corr of Corwin–Schultz S × abs mid |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → CsarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ CS S×{r,|r|} 格完。下一＝`abdi-ranaldo-return-crosscorr-htf`（AR mid-HL S × r；≠ CSARC／CSRC；≠ PSRC／PSARC；≠ AMIHUDARC／AMIHUDRC；≠ ESRC／RSRC／QRSRC；≠ Amihud／PS／CS／AR climax；≠ KLRC／KLARC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 CSRC／PSRC／PSARC／AMIHUDRC／AMIHUDARC／ESRC／RSRC／QRSRC／Amihud／PS／CS climax／TSD／TSS／TSK／LARGE_TRADE_SHARE／KYLE_OFI／到達／量符號／報價修訂等同構 PAUSE；≠ 假槓桿）。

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

失敗標籤：`n_is`×24；`e_is_nonpos`×17；`e_oos_nonpos`×15；`oos_keep`×6；`is_ratio`×6。

近失：`XAUUSD-CSARCHTF-H1-CsarcWith`（n_is=41；e_is≈+0.085；e_oos≈+0.040；is_ratio≈2.14；oos_keep≈0.468）— 樣本牆＋OOS 衰減（近 0.5）；**唔**放寬。  
次近：`XAUUSD-H4-CsarcWith`（n_is=18；is_ratio≈0.144）；`XAGUSD-H4-CsarcFade`（n_is=13；oos_keep≈0.215）。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；CS S×|r| 互相關可合成；≠ CSRC；≠ ESRC；≠ AMIHUDARC；≠ CS climax；≠ KLARC）。
- 全格 n_is＜100；正 edge 卡樣本牆／OOS 衰減。**唔**改閘／knob。

讀法：機制＝Corwin–Schultz 兩 bar HL 有效價差與滯後絕對 mid 回報互相關；≠ CSRC（有號 r）、≠ CS 水平高潮、≠ Amihud ILLIQ×|r|。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。CS×|r| 幾何成立但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。CS S×{r,|r|} 格耗盡。下一最短未暫停非同構＝**`abdi-ranaldo-return-crosscorr-htf`**（AR S × r）。

---

## 3）證據

- `research/evidence/thick_edge_corwin_schultz_abs_return_crosscorr_htf_2026_12_10/`
- summary sha256：`7a206a62ea0003d67940b7faffd001e6fc47871dd0d3c59e70d78eda3059f20a`
- handoff sha256：`3533ef257805bc476fcb67329162c11708ae41cc70c9f0c79e4c0ba35bf58d26`
- `lib/a6research/corwin_schultz_abs_return_crosscorr_htf_v1.py`／`corwin_schultz_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/corwin-schultz-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/316 （stack on #315）
- 手交 ts_hk：`2026-12-11 07:37:32`
- PAUSE：`CORWIN_SCHULTZ_ABS_RETURN_CROSSCORR_PAUSE`
