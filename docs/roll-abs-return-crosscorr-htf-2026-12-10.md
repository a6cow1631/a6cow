# 百倍所需厚邊搜尋 — roll-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 07:50（香港時間 UTC+8）  
Tracker：**AC-403**（父 **AC-131**；上游 ROLRC 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ ROLRC**；**≠ FHTRC／FHTARC**；**≠ ARRC／ARARC**；**≠ CSRC／CSARC**；**≠ PSRC／PSARC**；**≠ AMIHUDARC／AMIHUDRC**；**≠ ESRC／RSRC／QRSRC／ESRSARC／ESRSRC**；**≠ Roll／Amihud／PS／CS／AR／FHT climax**；**≠ KLRC／KLARC**；**≠ LTS／SLTS／LTCS／SLTCS×{r,|r|}**；**≠ TSD／TSS／TSK**；**≠ paused／假槓桿**。ROLRC 已耗盡。  
※ 族名鎖定 **`roll-abs-return-crosscorr-htf`** — Roll（1984）序列共變有效價差 S=2·√max(−γ₁,0)（COV_WIN=12）與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → RolarcFade／With／Both。  
期望≠保證。

上游：roll-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；Roll S×r 完）→ 可宣稱維持 PTISRC ≈0.2782%/日 → 本層。

---

## 一句

**族 `roll-abs-return-crosscorr-htf`（ROLARC：ROLARC_WIN=24；COV_WIN=12；lag-1 centered cross-corr of Roll serial-cov S × abs mid |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → RolarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ Roll S×{r,|r|} 格完。下一＝`effective-tick-return-crosscorr-htf`（Effective Tick × r；≠ ROLARC／ROLRC；≠ FHTRC／FHTARC；≠ ARRC／ARARC；≠ CSRC／CSARC；≠ PSRC／PSARC；≠ AMIHUDARC／AMIHUDRC；≠ ESRC／RSRC／QRSRC；≠ Roll／ET／Amihud／PS／CS／AR／FHT climax）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 ROLRC／FHTRC／FHTARC／ARRC／ARARC／CSRC／CSARC／PSRC／PSARC／AMIHUDRC／AMIHUDARC／ESRC／RSRC／QRSRC／Roll／Amihud／PS／CS／AR／FHT climax／TSD／TSS／TSK／LARGE_TRADE_SHARE／KYLE_OFI／到達／量符號／報價修訂等同構 PAUSE；≠ 假槓桿）。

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

失敗標籤：`n_is`×24；`e_oos_nonpos`×20；`e_is_nonpos`×18；`oos_keep`×6；`is_ratio`×4。

近失：`GBPUSD-ROLARCHTF-H4-RolarcFade`（n_is=29；e_is≈+0.162；e_oos≈−0.146；oos_keep≈−0.904）— 樣本牆＋OOS 非正；**唔**放寬。  
次近：`GBPUSD-H4-RolarcBoth`（同數）；`EURUSD-H1-RolarcWith`（n_is=74；e_is≈+0.046；e_oos 非正）；`XAUUSD-H4-RolarcWith`（n_is=13；e_is≈+0.626；e_oos 非正）。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；Roll S×|r| 互相關可合成；≠ ROLRC；≠ FHTARC；≠ Roll climax；≠ AMIHUDARC；≠ CSARC；≠ KLARC）。
- 全格 n_is＜100；H4 正 IS 卡樣本＋OOS。**唔**改閘／knob。

讀法：機制＝Roll 序列共變有效價差與滯後絕對 mid 回報互相關；≠ ROLRC（有號 r）、≠ Roll 水平高潮、≠ FHTARC。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。Roll×|r| 幾何成立但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。Roll S×{r,|r|} 格耗盡。下一最短未暫停非同構＝**`effective-tick-return-crosscorr-htf`**（Effective Tick × r）。

---

## 3）證據

- `research/evidence/thick_edge_roll_abs_return_crosscorr_htf_2026_12_10/`
- summary sha256：`2998d97113313172d28f424821bd946ba9b8169c816cfcef34ffa867020be75c`
- handoff sha256：`f8bac3423bba8f5a5f6b05f2ad1a9949ea5c3795c81c4fb3042784faaebec31f`
- `lib/a6research/roll_abs_return_crosscorr_htf_v1.py`／`roll_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/roll-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/322（stack on #321）
- 手交 ts_hk：`2026-12-11 07:50:59`
- PAUSE：`ROLL_ABS_RETURN_CROSSCORR_PAUSE`
