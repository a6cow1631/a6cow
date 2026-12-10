# 百倍所需厚邊搜尋 — amihud-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 07:27（香港時間 UTC+8）  
Tracker：**AC-393**（父 **AC-131**；上游 AMIHUDRC 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ AMIHUDRC**；**≠ Amihud climax**；**≠ KLRC／KLARC**；**≠ LTS／SLTS／LTCS／SLTCS×{r,|r|}**；**≠ TSD／TSS／TSK**；**≠ paused／假槓桿**。AMIHUDRC 已耗盡。  
※ 族名鎖定 **`amihud-abs-return-crosscorr-htf`** — Amihud（2002）ILLIQ=mean(|r|/V)（AMIHUD_WIN=12）與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → AmihudarcFade／With／Both。  
期望≠保證。

上游：amihud-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；ILLIQ×r 完）→ 可宣稱維持 PTISRC ≈0.2782%/日 → 本層。

---

## 一句

**族 `amihud-abs-return-crosscorr-htf`（AMIHUDARC：AMIHUDARC_WIN=24；AMIHUD_WIN=12；lag-1 centered cross-corr of Amihud ILLIQ × abs mid |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → AmihudarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ Amihud ILLIQ×{r,|r|} 格完。下一＝`pastor-stambaugh-return-crosscorr-htf`（PS γ × r；≠ AMIHUDARC／AMIHUDRC；≠ Amihud／PS climax；≠ KLRC／KLARC；≠ 份額／規模矩格）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 AMIHUDRC／Amihud climax／TSD／TSS／TSK／LARGE_TRADE_SHARE／KYLE_OFI／VPIN／ABSORPTION／PIN／GH／到達／量符號／報價修訂／價差等同構 PAUSE；≠ 假槓桿）。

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

失敗標籤：`n_is`×24；`e_oos_nonpos`×17；`e_is_nonpos`×15；`oos_keep`×6；`is_ratio`×6；`e_is_knife`×2。

近失：`XAUUSD-AMIHUDARCHTF-H4-AmihudarcWith`（n_is=29；e_is≈+0.171；e_oos≈+0.112；is_ratio≈1.53；oos_keep≈0.65）— **僅**樣本牆；其餘閘已過；**唔**放寬。  
次近：`XAUUSD-H1-AmihudarcFade`（n_is=94；e_is≈+0.058；e_oos≈+0.104；is_ratio≈0.557）— 樣本牆＋IS≪OOS；**唔**放寬。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；ILLIQ×|r| 互相關可合成；≠ AMIHUDRC；≠ Amihud climax；≠ KLARC；≠ UVARC）。
- 全格 n_is＜100；H4 正 edge 卡樣本牆。**唔**改閘／knob。

讀法：機制＝Amihud 非流動性水平與滯後絕對 mid 回報互相關；≠ AMIHUDRC（有號 r）、≠ Amihud 水平高潮、≠ Kyle λ×|r|。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。Amihud ILLIQ×|r| 幾何成立但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。Amihud ILLIQ×{r,|r|} 格耗盡。下一最短未暫停非同構＝**`pastor-stambaugh-return-crosscorr-htf`**（PS γ × r）。

---

## 3）證據

- `research/evidence/thick_edge_amihud_abs_return_crosscorr_htf_2026_12_10/`
- summary sha256：`80d0408825211da0fc04692613aa667833934212b01610cd707d35a089df7d06`
- handoff sha256：`65732d3c5a81d15cee3ba34bf6449d46f652571fbf0782e6fce152c298cfdc2a`
- `lib/a6research/amihud_abs_return_crosscorr_htf_v1.py`／`amihud_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/amihud-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/312 （stack on #311）
- 手交 ts_hk：`2026-12-11 07:26:30`
- PAUSE：`AMIHUD_ABS_RETURN_CROSSCORR_PAUSE`
