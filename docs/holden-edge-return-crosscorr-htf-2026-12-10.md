# 百倍所需厚邊搜尋 — holden-edge-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 07:59（香港時間 UTC+8）  
Tracker：**AC-406**（父 **AC-131**；上游 ET S×{r,|r|} 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ ETRC／ETARC**；**≠ ROLRC／ROLARC**；**≠ FHTRC／FHTARC**；**≠ ARRC／ARARC**；**≠ CSRC／CSARC**；**≠ PSRC／PSARC**；**≠ AMIHUDARC／AMIHUDRC**；**≠ ESRC／RSRC／QRSRC／ESRSARC／ESRSRC**；**≠ EDGE／ET／Roll／Amihud／PS／CS／AR／FHT climax**；**≠ KLRC／KLARC**；**≠ LTS／SLTS／LTCS／SLTCS×{r,|r|}**；**≠ TSD／TSS／TSK**；**≠ paused／假槓桿**。ET S×{r,|r|} 已耗盡。  
※ 族名鎖定 **`holden-edge-return-crosscorr-htf`** — Holden（2009）EDGE 兩矩 GMM 有效價差 S（EDGE_WIN=24）與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → HercFade／With／Both。  
期望≠保證。

上游：effective-tick-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；ET S×|r| 完；ET S×{r,|r|} 格耗盡）→ 可宣稱維持 PTISRC ≈0.2782%/日 → 本層。

---

## 一句

**族 `holden-edge-return-crosscorr-htf`（HERC：HERC_WIN=24；EDGE_WIN=24；lag-1 centered cross-corr of Holden EDGE S × signed mid r；|ρ|≥CLIMAX_MULT·mean 後淡化 → HercFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 2／24。袖疊加 session_order OOS≈0.2328%/日（ortho base≈0.2565%；抬升 −0.0238pp；准入 2；solo≈0.0668%）。可宣稱維持先前 PTISRC ≈0.2782%/日（唔採負抬升袖為宣稱）。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`PASS_BELOW_0P61`。※ 下一＝`holden-edge-abs-return-crosscorr-htf`（EDGE S × |r|；≠ HERC；≠ ETRC／ETARC；≠ ROLRC／ROLARC；≠ FHTRC／FHTARC；≠ ARRC／ARARC；≠ CSRC／CSARC；≠ PSRC／PSARC；≠ AMIHUDARC／AMIHUDRC；≠ ESRC／RSRC／QRSRC；≠ EDGE／ET／Roll／Amihud／PS／CS／AR／FHT climax）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 ETRC／ETARC／ROLRC／ROLARC／FHTRC／FHTARC／ARRC／ARARC／CSRC／CSARC／PSRC／PSARC／AMIHUDRC／AMIHUDARC／ESRC／RSRC／QRSRC／EDGE／ET／Roll／Amihud／PS／CS／AR／FHT climax／TSD／TSS／TSK／LARGE_TRADE_SHARE／KYLE_OFI／到達／量符號／報價修訂等同構 PAUSE；≠ 假槓桿）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **2** |
| 袖疊加主測 | **≈0.2328%/日**（相對 ortho base 抬升 −0.0238pp） |
| 最佳 solo 過閘 | **≈0.0668%/日**（XAU H1 HercFade／Both） |
| 可宣稱主測 | **≈0.2782%/日**（維持 PTISRC；唔採負抬升） |
| 相對 0.61% | **差 ≈2.20×** |

過閘線：
- `XAUUSD-HERCHTF-H1-HercFade-L24-F6-W24-I24-TS48` — n_is=107；e_is≈+0.123；e_oos≈+0.161；is_ratio≈0.764；oos_keep≈1.309
- `XAUUSD-HERCHTF-H1-HercBoth-L24-F6-W24-I24-TS48` — 同數（Both≡Fade 路徑）

失敗標籤：`e_is_nonpos`×17；`e_oos_nonpos`×15；`n_is`×12；`is_ratio`×4；`oos_keep`×3。

近失：`XAUUSD-H4-HercWith`（n_is=23；e_is≈+0.146；e_oos≈+0.066；oos_keep≈0.449）；`XAGUSD-H4-HercFade／Both`（n_is=28；雙正邊；is_ratio≈0.365）。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；2 線過 IS-stable；≠ ETRC；≠ ETARC；≠ EDGE climax；≠ ROLRC；≠ ESRC；≠ AMIHUDRC；≠ KLRC）。
- 疊加准入後主測低於 ortho／PTISRC（負抬升）；solo≪0.61%。**唔**改閘／knob。

讀法：機制＝Holden EDGE 兩矩 GMM 有效價差與滯後有號 mid 回報互相關；≠ EDGE 水平高潮、≠ ETRC、≠ ROLRC、≠ ESRC。

---

## 2）判定

**`PASS_BELOW_0P61`**。EDGE×r 有結構且 2 線過閘，但疊加≈0.2328%/日、抬升負；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。下一最短未暫停非同構＝**`holden-edge-abs-return-crosscorr-htf`**（EDGE S × |r|）。

---

## 3）證據

- `research/evidence/thick_edge_holden_edge_return_crosscorr_htf_2026_12_10/`
- summary sha256：`9a1b562e9eea2bfc1d7151b7ea87470e9e7e7e13faa5999165694337147966e4`
- handoff sha256：`76b793eb545b15d48287bfb01bd4a0ebd8430d27a0d4ed11e2c1cd05dd88da2e`
- `lib/a6research/holden_edge_return_crosscorr_htf_v1.py`／`holden_edge_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/holden-edge-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/325（stack on #324）
- 手交 ts_hk：`2026-12-11 07:59:37`
- PAUSE：`HOLDEN_EDGE_RETURN_CROSSCORR_PAUSE`
