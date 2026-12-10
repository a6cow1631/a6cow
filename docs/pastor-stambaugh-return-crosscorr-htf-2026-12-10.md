# 百倍所需厚邊搜尋 — pastor-stambaugh-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 07:29（香港時間 UTC+8）  
Tracker：**AC-394**（父 **AC-131**；上游 Amihud ILLIQ×{r,|r|} 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ AMIHUDARC／AMIHUDRC**；**≠ Amihud／PS climax**；**≠ KLRC／KLARC**；**≠ LTS／SLTS／LTCS／SLTCS×{r,|r|}**；**≠ TSD／TSS／TSK**；**≠ paused／假槓桿**。Amihud ILLIQ×{r,|r|} 已耗盡。  
※ 族名鎖定 **`pastor-stambaugh-return-crosscorr-htf`** — Pastor–Stambaugh（2003）流動性創新 L=−γ（PS_WIN=20；signed-volume 迴歸對 signed mid r）與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → PsrcFade／With／Both。  
期望≠保證。

上游：amihud-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；ILLIQ×|r| 完；Amihud ILLIQ×{r,|r|} 格耗盡）→ 可宣稱維持 PTISRC ≈0.2782%/日 → 本層。

---

## 一句

**族 `pastor-stambaugh-return-crosscorr-htf`（PSRC：PSRC_WIN=24；PS_WIN=20；lag-1 centered cross-corr of Pastor–Stambaugh L=−γ × signed mid r；|ρ|≥CLIMAX_MULT·mean 後淡化 → PsrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`pastor-stambaugh-abs-return-crosscorr-htf`（PS L=−γ × |r|；≠ PSRC；≠ AMIHUDARC／AMIHUDRC；≠ Amihud／PS climax；≠ KLRC／KLARC；≠ 份額／規模矩格）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 AMIHUDRC／AMIHUDARC／Amihud climax／PS climax／TSD／TSS／TSK／LARGE_TRADE_SHARE／KYLE_OFI／VPIN／ABSORPTION／PIN／GH／到達／量符號／報價修訂／價差等同構 PAUSE；≠ 假槓桿）。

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

失敗標籤：`e_is_nonpos`×18；`n_is`×18；`e_oos_nonpos`×17；`oos_keep`×5；`is_ratio`×5。

近失：`XAGUSD-PSRCHTF-H4-PsrcWith`（n_is=31；e_is≈+0.104；e_oos≈+0.058；is_ratio≈1.80；oos_keep≈0.556）— **僅**樣本牆；其餘閘已過；**唔**放寬。  
次近：`XAUUSD-H1-PsrcWith`（n_is=111；e_is≈+0.183；e_oos≈+0.044；is_ratio≈4.19；oos_keep≈0.239）— OOS 衰減牆；**唔**放寬。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；PS L=−γ × r 互相關可合成；≠ AMIHUDRC／AMIHUDARC；≠ Amihud／PS climax；≠ KLRC；≠ LTSRC）。
- 多數格 n_is＜100 或 e_is／e_oos 非正；H4 正 edge 卡樣本牆。**唔**改閘／knob。

讀法：機制＝Pastor–Stambaugh 流動性創新與滯後有號 mid 回報互相關；≠ Amihud ILLIQ×r／|r|、≠ PS 水平高潮、≠ Kyle λ×r。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。PS γ×r 幾何成立但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。下一最短未暫停非同構＝**`pastor-stambaugh-abs-return-crosscorr-htf`**（PS L=−γ × |r|）。

---

## 3）證據

- `research/evidence/thick_edge_pastor_stambaugh_return_crosscorr_htf_2026_12_10/`
- summary sha256：`125ceb19127fa87904ec7a70bbb0bafe29ca0354b137ce1099423b75334b658b`
- handoff sha256：`14b066761f5e3ffa1090709f6efe1364df1121b4670afd7c1deaf6d4820a4f52`
- `lib/a6research/pastor_stambaugh_return_crosscorr_htf_v1.py`／`pastor_stambaugh_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/pastor-stambaugh-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/313 （stack on #312）
- 手交 ts_hk：`2026-12-11 07:29:13`
- PAUSE：`PASTOR_STAMBAUGH_RETURN_CROSSCORR_PAUSE`
