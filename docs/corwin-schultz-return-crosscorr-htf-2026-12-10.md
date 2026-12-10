# 百倍所需厚邊搜尋 — corwin-schultz-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 07:35（香港時間 UTC+8）  
Tracker：**AC-396**（父 **AC-131**；上游 PS L×{r,|r|} 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ PSRC／PSARC**；**≠ AMIHUDARC／AMIHUDRC**；**≠ ESRC／RSRC／QRSRC／ESRSARC／ESRSRC**；**≠ Amihud／PS／CS climax**；**≠ KLRC／KLARC**；**≠ LTS／SLTS／LTCS／SLTCS×{r,|r|}**；**≠ TSD／TSS／TSK**；**≠ paused／假槓桿**。PS L×{r,|r|} 已耗盡。  
※ 族名鎖定 **`corwin-schultz-return-crosscorr-htf`** — Corwin–Schultz（2012）兩 bar HL 有效價差 S（CS_PAIR=2）與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → CsrcFade／With／Both。  
期望≠保證。

上游：pastor-stambaugh-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；PS L×|r| 完；PS L×{r,|r|} 格耗盡）→ 可宣稱維持 PTISRC ≈0.2782%/日 → 本層。

---

## 一句

**族 `corwin-schultz-return-crosscorr-htf`（CSRC：CSRC_WIN=24；CS_PAIR=2；lag-1 centered cross-corr of Corwin–Schultz S × signed mid r；|ρ|≥CLIMAX_MULT·mean 後淡化 → CsrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`corwin-schultz-abs-return-crosscorr-htf`（CS S × |r|；≠ CSRC；≠ PSRC／PSARC；≠ AMIHUDARC／AMIHUDRC；≠ ESRC／RSRC／QRSRC；≠ Amihud／PS／CS climax；≠ KLRC／KLARC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 PSRC／PSARC／AMIHUDRC／AMIHUDARC／ESRC／RSRC／QRSRC／Amihud／PS／CS climax／TSD／TSS／TSK／LARGE_TRADE_SHARE／KYLE_OFI／VPIN／到達／量符號／報價修訂等同構 PAUSE；≠ 假槓桿）。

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

失敗標籤：`n_is`×24；`e_is_nonpos`×17；`e_oos_nonpos`×13；`is_ratio`×11；`oos_keep`×3。

近失：`XAUUSD-CSRCHTF-H4-CsrcWith`（n_is=29；e_is≈+0.181；e_oos≈+0.529；is_ratio≈0.341）— 樣本牆＋IS≪OOS；**唔**放寬。  
次近：`XAUUSD-H1-CsrcWith`（n_is=72；is_ratio≈0.136）；`GBPUSD-H4-CsrcFade`（n_is=12）。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；CS S×r 互相關可合成；≠ ESRC；≠ PSRC；≠ CS climax；≠ AMIHUDRC；≠ KLRC）。
- 全格 n_is＜100；正 edge 卡樣本牆／IS≪OOS。**唔**改閘／knob。

讀法：機制＝Corwin–Schultz 兩 bar HL 有效價差與滯後有號 mid 回報互相關；≠ ESRC（|C−M|/M×r）、≠ CS 水平高潮、≠ PS L×r。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。CS×r 幾何成立但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。下一最短未暫停非同構＝**`corwin-schultz-abs-return-crosscorr-htf`**（CS S × |r|）。

---

## 3）證據

- `research/evidence/thick_edge_corwin_schultz_return_crosscorr_htf_2026_12_10/`
- summary sha256：`bb6e32a1b55e7ed0948a7a608bf70bf30f3e08413945c493bb2d373f183933c7`
- handoff sha256：`587410cc3816e14479b001998db902520f0e477f41aab9cbc5e5895798131ccb`
- `lib/a6research/corwin_schultz_return_crosscorr_htf_v1.py`／`corwin_schultz_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/corwin-schultz-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/315 （stack on #314）
- 手交 ts_hk：`2026-12-11 07:35:15`
- PAUSE：`CORWIN_SCHULTZ_RETURN_CROSSCORR_PAUSE`
