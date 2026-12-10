# 百倍所需厚邊搜尋 — amihud-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 07:25（香港時間 UTC+8）  
Tracker：**AC-392**（父 **AC-131**；SLTCSARC 耗盡後最短未暫停非同構）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ Amihud climax**；**≠ TSD／TSS／TSK**（TRADE_SIZE_DISPERSION／MOMENT_PAUSE）；**≠ LTS／SLTS／LTCS／SLTCS×{r,|r|}**；**≠ KLRC／KLARC／OFIRC／OFIARC／VPIRC／VPINARC／ABRC／ABARC／PINRC／PINARC／GHRC／GHARC**；**≠ QS／RHL／DR／TID／PTIS／IAS**；**≠ 到達／量符號／報價修訂／價差格**；**≠ paused／假槓桿**。SLTCSARC 已耗盡；禁再開 TSD。  
※ 族名鎖定 **`amihud-return-crosscorr-htf`** — Amihud（2002）ILLIQ=mean(|r|/V)（AMIHUD_WIN=12）與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → AmihudrcFade／With／Both。  
期望≠保證。

選層理由：LTS／SLTS／LTCS／SLTCS×{r,|r|} 格完；TSD／TSS／TSK 已 PAUSE。Amihud climax 已耗盡但 **ILLIQ×r 互相關格未開** → 最短未暫停非同構。

上游：signed-large-trade-count-share-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24）→ 可宣稱維持 PTISRC ≈0.2782%/日 → 本層。

---

## 一句

**族 `amihud-return-crosscorr-htf`（AMIHUDRC：AMIHUDRC_WIN=24；AMIHUD_WIN=12；lag-1 centered cross-corr of Amihud ILLIQ × signed mid r；|ρ|≥CLIMAX_MULT·mean 後淡化 → AmihudrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`amihud-abs-return-crosscorr-htf`（ILLIQ × |r|；≠ AMIHUDRC；≠ Amihud climax；≠ KLRC／KLARC；≠ 份額／規模矩／到達／量符號／報價修訂／價差格）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 TRADE_SIZE_DISPERSION／MOMENT／LARGE_TRADE_SHARE／VOLUME_SIGN／TRADE_ARRIVAL／QUOTE_REVISION／SPREAD／KYLE_OFI／VPIN／ABSORPTION／PIN／GH／QS／RHL／DR／TID／PTIS／IAS 等同構 PAUSE；≠ Amihud climax／Kyle／OFI／VPIN／Roll／CS／Pastor climax／假槓桿）。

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

失敗標籤：`n_is`×21；`e_is_nonpos`×18；`e_oos_nonpos`×18；`is_ratio`×4；`oos_keep`×2。

近失：`EURUSD-AMIHUDRCHTF-H4-AmihudrcWith`（n_is=27；e_is≈+0.140；e_oos≈+0.185；is_ratio≈0.754；oos_keep≈1.33）— **僅**樣本牆；其餘閘已過；**唔**放寬。  
次近：`XAUUSD-H4-AmihudrcWith`（n_is=24；e_is≈+0.375；e_oos≈+0.525；is_ratio≈0.714）— 同樣僅 n_is。  
有樣本：`XAUUSD-H1-AmihudrcFade`（n_is=106；e_is≈+0.058；e_oos≈−0.326）— OOS 牆；**唔**放寬。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；ILLIQ×r 互相關可合成；≠ Amihud climax；≠ KLRC；≠ UVRC）。
- H4 正 edge 卡樣本牆；H1 有 n_is≥100 但 OOS 崩。**唔**改閘／knob。

讀法：機制＝Amihud 非流動性水平與滯後有號 mid 回報互相關；≠ Amihud 水平高潮淡化、≠ Kyle |ΔP|/|Σs|×r、≠ 無號量×r。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。Amihud ILLIQ×r 幾何成立但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。下一最短未暫停非同構＝**`amihud-abs-return-crosscorr-htf`**（ILLIQ × |r|）。

---

## 3）證據

- `research/evidence/thick_edge_amihud_return_crosscorr_htf_2026_12_10/`
- summary sha256：`8c6d4b5b8e21b9fb77f4f3e0ba881ab7c22d7db5dfc9e69626363d0406bb3b7e`
- handoff sha256：`3d7f4812dde6a1da66e212ae611824e020d882552f21c3b726cc682a20d214cd`
- `lib/a6research/amihud_return_crosscorr_htf_v1.py`／`amihud_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/amihud-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/311 （stack on #310）
- 手交 ts_hk：`2026-12-11 07:24:06`
- PAUSE：`AMIHUD_RETURN_CROSSCORR_PAUSE`
