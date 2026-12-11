# 百倍所需厚邊搜尋 — garman-klass-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 08:20（香港時間 UTC+8）  
Tracker：**AC-408**（父 **AC-131**；上游 HEARC 0／24；HGRC／HGARC 禁重開 AC-350／351）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ HGRC／HGARC**；**≠ HERC／HEARC**；**≠ ETRC／ETARC**；**≠ ROLRC／ROLARC**；**≠ FHTRC／FHTARC**；**≠ ARRC／ARARC**；**≠ CSRC／CSARC**；**≠ PSRC／PSARC**；**≠ AMIHUDARC／AMIHUDRC**；**≠ ESRC／RSRC／QRSRC／ESRSARC／ESRSRC**；**≠ Parkinson≅QRSRC**；**≠ EDGE／ET／Roll／Amihud／PS／CS／AR／FHT／HG climax**；**≠ KLRC／KLARC**；**≠ LTS／SLTS／LTCS／SLTCS×{r,|r|}**；**≠ TSD／TSS／TSK**；**≠ paused／假槓桿**。  
※ 族名鎖定 **`garman-klass-return-crosscorr-htf`** — Garman–Klass（1980）OHLC-vol σ＝√max(0.5·(ln(H/L))²−(2ln2−1)·(ln(C/O))², 0) 與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → GkrcFade／With／Both。  
期望≠保證。

上游：holden-edge-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；EDGE S×{r,|r|} 完）＋HGRC／HGARC 禁重開 → 可宣稱維持 PTISRC ≈0.2782%/日 → 本層（Parkinson HL-only 驗出 ≅ QRSRC，跳過）。

---

## 一句

**族 `garman-klass-return-crosscorr-htf`（GKRC：GKRC_WIN=24；lag-1 centered cross-corr of Garman–Klass OHLC-vol σ × signed mid r；|ρ|≥CLIMAX_MULT·mean 後淡化 → GkrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`garman-klass-abs-return-crosscorr-htf`（GK σ × |r|；≠ GKRC；≠ QRSRC；≠ Parkinson；≠ ESRC／RSRC；≠ HGRC／HGARC；≠ HERC／HEARC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 preferences 內所有 *_PAUSE 含 HGRC／HGARC／HERC／HEARC／ET／Roll／FHT／AR／CS／PS／Amihud／LTS／impact／PIN／GH／QS／RHL／DR／TID／PTIS／IAS／價差×r 等；≠ Parkinson≅QRSRC；≠ 假槓桿）。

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

失敗標籤：`n_is`×24；`e_is_nonpos`×20；`e_oos_nonpos`×14；`is_ratio`×10；`oos_keep`×3。

近失：`XAUUSD-GKRCHTF-H4-GkrcWith`（n_is=25；e_is≈+0.047；e_oos≈+0.202；is_ratio≈0.235）— 樣本牆＋is_ratio；**唔**放寬。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；固定 H/L 下 OC 項可令 GK 動而 Q 近靜 → ≠ QRSRC／Parkinson；≠ ESRC；≠ CSRC）。
- 實盤 24 格全敗於 n_is／邊／OOS。**唔**改閘／knob。

讀法：機制＝Garman–Klass OHLC 波動與滯後有號 mid 回報互相關；≠ QRSRC 線性相對高低差、≠ Parkinson 純 HL（≅QRSRC）、≠ ESRC／CS／Roll。

選層說明：HEARC 後最短候選 Parkinson×r 幾何驗出與 QRSRC 近共線 → 棄；改 GK（含 OC 項）為最短未暫停非同構。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。GK×r 幾何成立但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。下一最短未暫停非同構＝**`garman-klass-abs-return-crosscorr-htf`**（GK σ × |r|）。

---

## 3）證據

- `research/evidence/thick_edge_garman_klass_return_crosscorr_htf_2026_12_10/`
- summary sha256：`96a2ded575bc95f1929f8ff31acf4ad4f9418ad60e39e2f0f3dd9edb37e8871d`
- handoff sha256：`39c88bcd63298fc4e3e3048375773e09982a5faa1c7463d2752b76fd4c205e9f`
- `lib/a6research/garman_klass_return_crosscorr_htf_v1.py`／`garman_klass_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/garman-klass-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/327（stack on #326）
- 手交 ts_hk：`2026-12-11 08:08:32`
- PAUSE：`GARMAN_KLASS_RETURN_CROSSCORR_PAUSE`
