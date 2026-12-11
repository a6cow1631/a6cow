# 百倍所需厚邊搜尋 — holden-edge-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 08:01（香港時間 UTC+8）  
Tracker：**AC-407**（父 **AC-131**；上游 HERC PASS_BELOW 後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ HERC**；**≠ ETRC／ETARC**；**≠ ROLRC／ROLARC**；**≠ FHTRC／FHTARC**；**≠ ARRC／ARARC**；**≠ CSRC／CSARC**；**≠ PSRC／PSARC**；**≠ AMIHUDARC／AMIHUDRC**；**≠ ESRC／RSRC／QRSRC／ESRSARC／ESRSRC**；**≠ EDGE／ET／Roll／Amihud／PS／CS／AR／FHT climax**；**≠ KLRC／KLARC**；**≠ LTS／SLTS／LTCS／SLTCS×{r,|r|}**；**≠ TSD／TSS／TSK**；**≠ paused／假槓桿**。HERC 2／24 PASS_BELOW、疊加稀釋。  
※ 族名鎖定 **`holden-edge-abs-return-crosscorr-htf`** — Holden（2009）EDGE 兩矩 GMM 有效價差 S（EDGE_WIN=24）與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → HearcFade／With／Both。  
期望≠保證。

上游：holden-edge-return-crosscorr-htf PASS_BELOW_0P61（2／24；疊加稀釋）→ 可宣稱維持 PTISRC ≈0.2782%/日 → 本層。

---

## 一句

**族 `holden-edge-abs-return-crosscorr-htf`（HEARC：HEARC_WIN=24；EDGE_WIN=24；lag-1 centered cross-corr of Holden EDGE S × abs mid |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → HearcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ EDGE S×{r,|r|} 格完。下一＝`hasbrouck-gibbs-return-crosscorr-htf`（Hasbrouck–Gibbs latent-q × r；≠ HEARC／HERC；≠ ETRC／ETARC；≠ ROLRC／ROLARC；≠ FHTRC／FHTARC；≠ ARRC／ARARC；≠ CSRC／CSARC；≠ PSRC／PSARC；≠ AMIHUDARC／AMIHUDRC；≠ ESRC／RSRC／QRSRC；≠ EDGE／ET／Roll／Gibbs／Amihud／PS／CS／AR／FHT climax）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 HERC／ETRC／ETARC／ROLRC／ROLARC／FHTRC／FHTARC／ARRC／ARARC／CSRC／CSARC／PSRC／PSARC／AMIHUDRC／AMIHUDARC／ESRC／RSRC／QRSRC／EDGE／ET／Roll／Amihud／PS／CS／AR／FHT climax／TSD／TSS／TSK／LARGE_TRADE_SHARE／KYLE_OFI／到達／量符號／報價修訂等同構 PAUSE；≠ 假槓桿）。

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

失敗標籤：`n_is`×18；`e_is_nonpos`×17；`e_oos_nonpos`×17；`is_ratio`×7；`oos_keep`×6。

近失：`XAUUSD-HEARCHTF-H1-HearcWith`（n_is=116；e_is≈+0.043；e_oos≈+0.182；is_ratio≈0.238）— **僅** is_ratio 牆；樣本已達；**唔**放寬。  
次近：`XAGUSD-H1-HearcFade／Both`（n_is=87；e_is≈+0.107；e_oos 非正）。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；EDGE S×|r| 互相關可合成；≠ HERC；≠ EDGE climax；≠ ETARC；≠ ROLARC；≠ AMIHUDARC；≠ CSARC；≠ KLARC）。
- 有 n_is≥100 雙正邊格，卡 is_ratio。**唔**改閘／knob。

讀法：機制＝Holden EDGE 兩矩 GMM 有效價差與滯後絕對 mid 回報互相關；≠ HERC（有號 r）、≠ EDGE 水平高潮、≠ ETARC。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。EDGE×|r| 幾何成立但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。EDGE S×{r,|r|} 格耗盡。下一最短未暫停非同構＝**`hasbrouck-gibbs-return-crosscorr-htf`**（Hasbrouck–Gibbs × r）。

---

## 3）證據

- `research/evidence/thick_edge_holden_edge_abs_return_crosscorr_htf_2026_12_10/`
- summary sha256：`cd8d3904e8f89e5efd67afb91ba05be24b928685829810b34da11234bda54928`
- handoff sha256：`7bb0d2f937b9b71d61455a1da3d53f86ed6c0c072355305a7cb05c680a42b992`
- `lib/a6research/holden_edge_abs_return_crosscorr_htf_v1.py`／`holden_edge_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/holden-edge-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/326（stack on #325）
- 手交 ts_hk：`2026-12-11 08:01:59`
- PAUSE：`HOLDEN_EDGE_ABS_RETURN_CROSSCORR_PAUSE`
