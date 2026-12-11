# 百倍所需厚邊搜尋 — meilijson-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 08:25（香港時間 UTC+8）  
Tracker：**AC-415**（父 **AC-131**；上游 MEIRC 0／24）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ MEIRC**；**≠ ROSATARC／ROSATRC**；**≠ YZARC／YZRC**；**≠ GKARC／GKRC**；**≠ Parkinson／QRSRC**；**≠ RSRC（realized-spread）**；**≠ HERC／HEARC**；**≠ ETRC／ETARC**；**≠ ROLRC／ROLARC**；**≠ FHTRC／FHTARC**；**≠ ARRC／ARARC**；**≠ CSRC／CSARC**；**≠ PSRC／PSARC**；**≠ AMIHUDARC／AMIHUDRC**；**≠ ESRC／ESRSARC／ESRSRC**；**≠ EDGE／ET／Roll／Amihud／PS／CS／AR／FHT／HG climax**；**≠ HGRC／HGARC**；**≠ KLRC／KLARC**；**≠ LTS×{r,|r|}**；**≠ TSD／TSS／TSK**；**≠ paused／假槓桿**。MEIRC 已耗盡；RS／YZ／GK 格已耗盡；Parkinson 已跳過（≅QRSRC）。  
※ 族名鎖定 **`meilijson-abs-return-crosscorr-htf`** — Meilijson（2009）OHLC vol σ̂ 與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → MeiarcFade／With／Both。  
期望≠保證。

上游：meilijson-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；Meilijson σ×r 完）→ 可宣稱維持 PTISRC ≈0.2782%/日 → 本層。

---

## 一句

**族 `meilijson-abs-return-crosscorr-htf`（MEIARC：MEIARC_WIN=24；lag-1 centered cross-corr of Meilijson OHLC vol σ × abs mid |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → MeiarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ Meilijson σ×{r,|r|} 格完。下一＝`alizadeh-brandt-diebold-return-crosscorr-htf`（ABD log-range vol × r；≠ MEIARC／MEIRC；≠ ROSATARC／ROSATRC；≠ YZARC／YZRC；≠ GKARC／GKRC；≠ Parkinson／QRSRC；≠ RSRC realized；≠ HGRC／HGARC；≠ HERC／HEARC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 MEIRC／RS／YZ／GK／HGRC／HGARC／HERC／HEARC／ET／Roll／FHT／AR／CS／PS／Amihud／EDGE／GH／paused；≠ Parkinson≅QRSRC；≠ RSRC realized；≠ 假槓桿）。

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

失敗標籤：`n_is`×24；`e_is_nonpos`×16；`e_oos_nonpos`×15；`is_ratio`×5；`oos_keep`×4；`e_is_knife`×2。

近失：`XAUUSD-MEIARCHTF-H1-MeiarcWith`（n_is=78；e_is≈+0.077；e_oos≈+0.125）— **僅** n_is 牆；**唔**放寬。  
次近：`XAUUSD-H4-MeiarcWith`（n_is=23；雙正邊；oos_keep≈0.394）；`GBPUSD-H4-MeiarcFade`（n_is=25；雙正邊；is_ratio≈0.217）。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；≠ MEIRC；≠ ROSATARC／YZARC／GKARC；≠ QRSRC／Parkinson；≠ RSRC realized）。
- 實盤 24 格全敗；近失僅樣本／OOS 保持牆。**唔**改閘／knob。

讀法：機制＝Meilijson OHLC 波動與滯後絕對 mid 回報互相關；≠ MEIRC 有號 r、≠ RS／YZ／GK、≠ QRSRC／Parkinson、≠ realized-spread。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。Meilijson×|r| 幾何成立但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。Meilijson σ×{r,|r|} 格耗盡。下一最短未暫停非同構＝**`alizadeh-brandt-diebold-return-crosscorr-htf`**（ABD × r）。

---

## 3）證據

- `research/evidence/thick_edge_meilijson_abs_return_crosscorr_htf_2026_12_10/`
- summary sha256：`d7e07235d894a43370e5bcb866f79b3d09e55df3e486ad98da18547ee31cc147`
- handoff sha256：`e9d28531b0a3e2a8845a91f6c0f1395750d40a8339419e63b5771baf05ac5b8e`
- `lib/a6research/meilijson_abs_return_crosscorr_htf_v1.py`／`meilijson_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/meilijson-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/334（stack on #333）
- 手交 ts_hk：`2026-12-11 08:25:58`
- PAUSE：`MEILIJSON_ABS_RETURN_CROSSCORR_PAUSE`
