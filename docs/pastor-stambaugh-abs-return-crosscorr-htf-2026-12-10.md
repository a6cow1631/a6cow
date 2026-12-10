# 百倍所需厚邊搜尋 — pastor-stambaugh-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 07:32（香港時間 UTC+8）  
Tracker：**AC-395**（父 **AC-131**；上游 PSRC 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ PSRC**；**≠ AMIHUDARC／AMIHUDRC**；**≠ Amihud／PS climax**；**≠ KLRC／KLARC**；**≠ LTS／SLTS／LTCS／SLTCS×{r,|r|}**；**≠ TSD／TSS／TSK**；**≠ paused／假槓桿**。PSRC 已耗盡。  
※ 族名鎖定 **`pastor-stambaugh-abs-return-crosscorr-htf`** — Pastor–Stambaugh（2003）流動性創新 L=−γ（PS_WIN=20）與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → PsarcFade／With／Both。  
期望≠保證。

上游：pastor-stambaugh-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；PS L×r 完）→ 可宣稱維持 PTISRC ≈0.2782%/日 → 本層。

---

## 一句

**族 `pastor-stambaugh-abs-return-crosscorr-htf`（PSARC：PSARC_WIN=24；PS_WIN=20；lag-1 centered cross-corr of Pastor–Stambaugh L=−γ × abs mid |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → PsarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ PS L×{r,|r|} 格完。下一＝`corwin-schultz-return-crosscorr-htf`（CS spread × r；≠ PSARC／PSRC；≠ AMIHUDARC／AMIHUDRC；≠ Amihud／PS／CS climax；≠ KLRC／KLARC；≠ 份額／規模矩格）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 PSRC／AMIHUDRC／AMIHUDARC／Amihud／PS climax／TSD／TSS／TSK／LARGE_TRADE_SHARE／KYLE_OFI／VPIN／ABSORPTION／PIN／GH／到達／量符號／報價修訂／價差等同構 PAUSE；≠ 假槓桿）。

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

失敗標籤：`n_is`×24；`e_is_nonpos`×17；`e_oos_nonpos`×16；`is_ratio`×8；`oos_keep`×3；`e_is_knife`×2。

近失：`XAUUSD-PSARCHTF-H1-PsarcFade`（n_is=85；e_is≈+0.089；e_oos≈+0.393；is_ratio≈0.226）— 樣本牆＋IS≪OOS；**唔**放寬。  
次近：`XAUUSD-H1-PsarcBoth`（同數；同牆）；`XAGUSD-H1-PsarcFade`（n_is=91；e_is_knife＋is_ratio）。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；PS L=−γ × |r| 互相關可合成；≠ PSRC；≠ AMIHUDARC；≠ PS climax；≠ KLARC）。
- 全格 n_is＜100；部分正 edge 卡樣本牆／IS≪OOS。**唔**改閘／knob。

讀法：機制＝Pastor–Stambaugh 流動性創新與滯後絕對 mid 回報互相關；≠ PSRC（有號 r）、≠ Amihud ILLIQ×|r|、≠ PS 水平高潮。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。PS γ×|r| 幾何成立但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。PS L×{r,|r|} 格耗盡。下一最短未暫停非同構＝**`corwin-schultz-return-crosscorr-htf`**（CS spread × r）。

---

## 3）證據

- `research/evidence/thick_edge_pastor_stambaugh_abs_return_crosscorr_htf_2026_12_10/`
- summary sha256：`f1882b2a4c19fdd542007e2b9459d2906a88400abbf7d68bae7c3f5e6a5efe14`
- handoff sha256：`4400a3f825e561b7af4c9784136034f878bf762dc28f90edafd5a9da03b5dd46`
- `lib/a6research/pastor_stambaugh_abs_return_crosscorr_htf_v1.py`／`pastor_stambaugh_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/pastor-stambaugh-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/314 （stack on #313）
- 手交 ts_hk：`2026-12-11 07:32:27`
- PAUSE：`PASTOR_STAMBAUGH_ABS_RETURN_CROSSCORR_PAUSE`
