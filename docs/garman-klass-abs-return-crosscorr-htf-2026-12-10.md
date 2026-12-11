# 百倍所需厚邊搜尋 — garman-klass-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 08:11（香港時間 UTC+8）  
Tracker：**AC-409**（父 **AC-131**；上游 GKRC 0／24 後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ GKRC**；**≠ Parkinson／QRSRC**；**≠ HERC／HEARC**；**≠ ETRC／ETARC**；**≠ ROLRC／ROLARC**；**≠ FHTRC／FHTARC**；**≠ ARRC／ARARC**；**≠ CSRC／CSARC**；**≠ PSRC／PSARC**；**≠ AMIHUDARC／AMIHUDRC**；**≠ ESRC／RSRC／ESRSARC／ESRSRC**；**≠ EDGE／ET／Roll／Amihud／PS／CS／AR／FHT／HG／GH climax**；**≠ HGRC／HGARC**；**≠ KLRC／KLARC**；**≠ LTS×{r,|r|}**；**≠ TSD／TSS／TSK**；**≠ paused／假槓桿**。GKRC 已耗盡；Parkinson 已跳過（≅QRSRC）。  
※ 族名鎖定 **`garman-klass-abs-return-crosscorr-htf`** — Garman–Klass（1980）OHLC-vol σ 與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → GkarcFade／With／Both。  
期望≠保證。

上游：garman-klass-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；GK σ×r 完）→ 可宣稱維持 PTISRC ≈0.2782%/日 → 本層。

---

## 一句

**族 `garman-klass-abs-return-crosscorr-htf`（GKARC：GKARC_WIN=24；lag-1 centered cross-corr of Garman–Klass OHLC-vol σ × abs mid |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → GkarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ GK σ×{r,|r|} 格完。下一＝`yang-zhang-return-crosscorr-htf`（Yang–Zhang OHLC+overnight vol × r；≠ GKARC／GKRC；≠ Parkinson／QRSRC；≠ HGRC／HGARC；≠ HERC／HEARC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 GKRC／HGRC／HGARC／HERC／HEARC／ET／Roll／FHT／AR／CS／PS／Amihud／EDGE／GH／paused；≠ Parkinson≅QRSRC；≠ 假槓桿）。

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

失敗標籤：`n_is`×24；`e_is_nonpos`×19；`e_oos_nonpos`×13；`is_ratio`×10；`oos_keep`×3；`e_is_knife`×1。

近失：`XAUUSD-GKARCHTF-H4-GkarcWith`（n_is=27；e_is≈+0.404；e_oos≈+0.453；is_ratio≈0.89；oos_keep 過）— **僅** n_is 牆；**唔**放寬。  
次近：`XAUUSD-H1-GkarcWith`（n_is=71；雙正邊；is_ratio≈0.208）。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；≠ GKRC；固定 H/L 下 OC 項可令 GK 動而 Q 近靜 → ≠ QRSRC／Parkinson）。
- 實盤 24 格全敗；近失僅樣本牆。**唔**改閘／knob。

讀法：機制＝Garman–Klass OHLC 波動與滯後絕對 mid 回報互相關；≠ GKRC 有號 r、≠ QRSRC／Parkinson。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。GK×|r| 幾何成立但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。GK σ×{r,|r|} 格耗盡。下一最短未暫停非同構＝**`yang-zhang-return-crosscorr-htf`**（Yang–Zhang × r）。

---

## 3）證據

- `research/evidence/thick_edge_garman_klass_abs_return_crosscorr_htf_2026_12_10/`
- summary sha256：`4f35a85e01d75ea3ca4b8f3054f802811ff9a44a985120998efb853a2b554f0d`
- handoff sha256：`84e0ac24cfa8256fdbfb4b45b7236158ebf4cb67f75bcc482fc0619746aebcd2`
- `lib/a6research/garman_klass_abs_return_crosscorr_htf_v1.py`／`garman_klass_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/garman-klass-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/328（stack on #327）
- 手交 ts_hk：`2026-12-11 08:11:04`
- PAUSE：`GARMAN_KLASS_ABS_RETURN_CROSSCORR_PAUSE`
