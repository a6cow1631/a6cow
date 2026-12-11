# 百倍所需厚邊搜尋 — rogers-satchell-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 08:21（香港時間 UTC+8）  
Tracker：**AC-413**（父 **AC-131**；上游 ROSATRC 0／24）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ ROSATRC**；**≠ YZARC／YZRC**；**≠ GKARC／GKRC**；**≠ Parkinson／QRSRC**；**≠ RSRC（realized-spread）**；**≠ HERC／HEARC**；**≠ ETRC／ETARC**；**≠ ROLRC／ROLARC**；**≠ FHTRC／FHTARC**；**≠ ARRC／ARARC**；**≠ CSRC／CSARC**；**≠ PSRC／PSARC**；**≠ AMIHUDARC／AMIHUDRC**；**≠ ESRC／ESRSARC／ESRSRC**；**≠ EDGE／ET／Roll／Amihud／PS／CS／AR／FHT／HG climax**；**≠ HGRC／HGARC**；**≠ KLRC／KLARC**；**≠ LTS×{r,|r|}**；**≠ TSD／TSS／TSK**；**≠ paused／假槓桿**。ROSATRC 已耗盡；YZ／GK 格已耗盡；Parkinson 已跳過（≅QRSRC）。  
※ 族名鎖定 **`rogers-satchell-abs-return-crosscorr-htf`** — Rogers–Satchell（1991）intraday vol σ̂ 與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → RosataFade／With／Both。  
※ Token **ROSATARC／Rosata\*** — ≠ realized-spread **RSRC／Rsrc\***；≠ **ROSATRC／Rosat\***。  
期望≠保證。

上游：rogers-satchell-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；RS σ×r 完）→ 可宣稱維持 PTISRC ≈0.2782%/日 → 本層。

---

## 一句

**族 `rogers-satchell-abs-return-crosscorr-htf`（ROSATARC：ROSATARC_WIN=24；lag-1 centered cross-corr of Rogers–Satchell intraday vol σ × abs mid |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → RosataFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ RS σ×{r,|r|} 格完。下一＝`meilijson-return-crosscorr-htf`（Meilijson OHLC vol × r；≠ ROSATARC／ROSATRC；≠ YZARC／YZRC；≠ GKARC／GKRC；≠ Parkinson／QRSRC；≠ RSRC realized；≠ HGRC／HGARC；≠ HERC／HEARC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 ROSATRC／YZ／GK／HGRC／HGARC／HERC／HEARC／ET／Roll／FHT／AR／CS／PS／Amihud／EDGE／GH／paused；≠ Parkinson≅QRSRC；≠ RSRC realized；≠ 假槓桿）。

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

失敗標籤：`n_is`×24；`e_is_nonpos`×16；`e_oos_nonpos`×16；`is_ratio`×5；`oos_keep`×5。

近失：`XAUUSD-ROSATARCHTF-H1-RosataWith`（n_is=65；e_is≈+0.238；e_oos≈+0.094；oos_keep≈0.395）— 樣本牆＋oos_keep；**唔**放寬。  
次近：`XAUUSD-H4-RosataWith`（n_is=37；雙正邊；is_ratio≈0.187）。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；≠ ROSATRC；≠ YZARC／GKARC；≠ QRSRC／Parkinson；≠ RSRC realized）。
- 實盤 24 格全敗；近失僅樣本／OOS 保持牆。**唔**改閘／knob。

讀法：機制＝Rogers–Satchell 日內波動與滯後絕對 mid 回報互相關；≠ ROSATRC 有號 r、≠ YZ／GK、≠ QRSRC／Parkinson、≠ realized-spread。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。RS×|r| 幾何成立但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。RS σ×{r,|r|} 格耗盡。下一最短未暫停非同構＝**`meilijson-return-crosscorr-htf`**（Meilijson × r）。

---

## 3）證據

- `research/evidence/thick_edge_rogers_satchell_abs_return_crosscorr_htf_2026_12_10/`
- summary sha256：`c723694e3a7610a408648d5f368d3bdc271ea774bfce829f72dc9b4593f0fbd0`
- handoff sha256：`c594438f7846430511d31f8e62de68005dec00ce39bcbd1da6ab17521bf3f458`
- `lib/a6research/rogers_satchell_abs_return_crosscorr_htf_v1.py`／`rogers_satchell_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/rogers-satchell-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/332（stack on #331）
- 手交 ts_hk：`2026-12-11 08:21:13`
- PAUSE：`ROGERS_SATCHELL_ABS_RETURN_CROSSCORR_PAUSE`
