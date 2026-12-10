# 百倍所需厚邊搜尋 — abdi-ranaldo-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 07:39（香港時間 UTC+8）  
Tracker：**AC-398**（父 **AC-131**；上游 CS S×{r,|r|} 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ CSRC／CSARC**；**≠ PSRC／PSARC**；**≠ AMIHUDARC／AMIHUDRC**；**≠ ESRC／RSRC／QRSRC／ESRSARC／ESRSRC**；**≠ Amihud／PS／CS／AR climax**；**≠ KLRC／KLARC**；**≠ LTS／SLTS／LTCS／SLTCS×{r,|r|}**；**≠ TSD／TSS／TSK**；**≠ paused／假槓桿**。CS S×{r,|r|} 已耗盡。  
※ 族名鎖定 **`abdi-ranaldo-return-crosscorr-htf`** — Abdi–Ranaldo（2017）中價相對高低有效價差 S（AR_PAIR=2）與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → ArrcFade／With／Both。  
期望≠保證。

上游：corwin-schultz-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；CS S×|r| 完；CS S×{r,|r|} 格耗盡）→ 可宣稱維持 PTISRC ≈0.2782%/日 → 本層。

---

## 一句

**族 `abdi-ranaldo-return-crosscorr-htf`（ARRC：ARRC_WIN=24；AR_PAIR=2；lag-1 centered cross-corr of Abdi–Ranaldo S × signed mid r；|ρ|≥CLIMAX_MULT·mean 後淡化 → ArrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`abdi-ranaldo-abs-return-crosscorr-htf`（AR S × |r|；≠ ARRC；≠ CSRC／CSARC；≠ PSRC／PSARC；≠ AMIHUDARC／AMIHUDRC；≠ ESRC／RSRC／QRSRC；≠ Amihud／PS／CS／AR climax；≠ KLRC／KLARC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 CSRC／CSARC／PSRC／PSARC／AMIHUDRC／AMIHUDARC／ESRC／RSRC／QRSRC／Amihud／PS／CS／AR climax／TSD／TSS／TSK／LARGE_TRADE_SHARE／KYLE_OFI／到達／量符號／報價修訂等同構 PAUSE；≠ 假槓桿）。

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

失敗標籤：`n_is`×24；`e_oos_nonpos`×15；`e_is_nonpos`×13；`oos_keep`×7；`is_ratio`×5。

近失：`XAUUSD-ARRCHTF-H1-ArrcFade`（n_is=80；e_is≈+0.033；e_oos≈+0.022；is_ratio≈1.51；oos_keep≈0.661）— **僅**樣本牆；其餘閘已過；**唔**放寬。  
次近：`XAUUSD-H4-ArrcFade`／`Both`（n_is=23；is_ratio≈0.248）。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；AR S×r 互相關可合成；≠ CSRC；≠ ESRC；≠ AR climax；≠ PSRC；≠ AMIHUDRC；≠ KLRC）。
- 全格 n_is＜100；H1 正 edge 卡樣本牆。**唔**改閘／knob。

讀法：機制＝Abdi–Ranaldo 中價相對高低有效價差與滯後有號 mid 回報互相關；≠ CSRC（CS 兩 bar HL×r）、≠ AR 水平高潮、≠ ESRC。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。AR×r 幾何成立但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。下一最短未暫停非同構＝**`abdi-ranaldo-abs-return-crosscorr-htf`**（AR S × |r|）。

---

## 3）證據

- `research/evidence/thick_edge_abdi_ranaldo_return_crosscorr_htf_2026_12_10/`
- summary sha256：`c747b2646b3793ddeb032dd9d77172254eb3a6d44600f75588ed8ba0aa338f82`
- handoff sha256：`327dad0b95d67e707658f5efa8b13d0e0ef9960e5476a4b4f5fdc7cdb230f1c3`
- `lib/a6research/abdi_ranaldo_return_crosscorr_htf_v1.py`／`abdi_ranaldo_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/abdi-ranaldo-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/317 （stack on #316）
- 手交 ts_hk：`2026-12-11 07:39:50`
- PAUSE：`ABDI_RANALDO_RETURN_CROSSCORR_PAUSE`
