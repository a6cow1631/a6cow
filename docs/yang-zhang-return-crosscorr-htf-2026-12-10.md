# 百倍所需厚邊搜尋 — yang-zhang-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 08:13（香港時間 UTC+8）  
Tracker：**AC-410**（父 **AC-131**；上游 GKARC 0／24；GK σ×{r,|r|} 格完）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ GKARC／GKRC**；**≠ Parkinson／QRSRC**；**≠ HERC／HEARC**；**≠ ETRC／ETARC**；**≠ ROLRC／ROLARC**；**≠ FHTRC／FHTARC**；**≠ ARRC／ARARC**；**≠ CSRC／CSARC**；**≠ PSRC／PSARC**；**≠ AMIHUDARC／AMIHUDRC**；**≠ ESRC／RSRC／ESRSARC／ESRSRC**；**≠ EDGE／ET／Roll／Amihud／PS／CS／AR／FHT／HG climax**；**≠ HGRC／HGARC**；**≠ KLRC／KLARC**；**≠ LTS×{r,|r|}**；**≠ TSD／TSS／TSK**；**≠ paused／假槓桿**。GK σ×{r,|r|} 已耗盡；Parkinson 已跳過（≅QRSRC）。  
※ 族名鎖定 **`yang-zhang-return-crosscorr-htf`** — Yang–Zhang（2000）OHLC+overnight vol σ̂（σ²=o²+k·c²+(1−k)·RS；o=ln(O/C_prev)）與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → YzrcFade／With／Both。  
期望≠保證。

上游：garman-klass-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；GK σ×{r,|r|} 完）→ 可宣稱維持 PTISRC ≈0.2782%/日 → 本層。

---

## 一句

**族 `yang-zhang-return-crosscorr-htf`（YZRC：YZRC_WIN=24；lag-1 centered cross-corr of Yang–Zhang OHLC+overnight vol σ × signed mid r；|ρ|≥CLIMAX_MULT·mean 後淡化 → YzrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`yang-zhang-abs-return-crosscorr-htf`（YZ σ × |r|；≠ YZRC；≠ GKARC／GKRC；≠ Parkinson／QRSRC；≠ HGRC／HGARC；≠ HERC／HEARC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 GKRC／GKARC／HGRC／HGARC／HERC／HEARC／ET／Roll／FHT／AR／CS／PS／Amihud／EDGE／GH／paused；≠ Parkinson≅QRSRC；≠ 假槓桿）。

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

失敗標籤：`n_is`×24；`e_is_nonpos`×22；`e_oos_nonpos`×15；`is_ratio`×9；`oos_keep`×2；`e_is_knife`×1。

近失：`XAGUSD-YZRCHTF-H4-YzrcWith`（n_is=14；e_is≈+0.165；e_oos≈−0.588）— 樣本牆＋OOS 負；**唔**放寬。  
次近：`GBPUSD-H1` 簇（n_is=79；雙負邊）。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；overnight-gap 路徑下 YZ CV ≫ GK／QRSRC → ≠ GKRC／Parkinson／QRSRC）。
- 實盤 24 格全敗於 n_is／邊／OOS。**唔**改閘／knob。

讀法：機制＝Yang–Zhang OHLC+隔夜波動與滯後有號 mid 回報互相關；≠ GK 無隔夜、≠ QRSRC／Parkinson。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。YZ×r 幾何成立但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。下一最短未暫停非同構＝**`yang-zhang-abs-return-crosscorr-htf`**（YZ σ × |r|）。

---

## 3）證據

- `research/evidence/thick_edge_yang_zhang_return_crosscorr_htf_2026_12_10/`
- summary sha256：`a8087d52d7f357efe6a8d301a8739eca821c983d90ce487b1f1e68d1098507bf`
- handoff sha256：`4e6bda9b823e77b773fe523664a3ddd2f9cc5ffb97903f62bdd73c5ae4b12be8`
- `lib/a6research/yang_zhang_return_crosscorr_htf_v1.py`／`yang_zhang_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/yang-zhang-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/329（stack on #328）
- 手交 ts_hk：`2026-12-11 08:13:42`
- PAUSE：`YANG_ZHANG_RETURN_CROSSCORR_PAUSE`
