# 百倍所需厚邊搜尋 — vpin-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 04:18（香港時間 UTC+8）  
Tracker：**AC-342**（父 **AC-131**；上游 kyle-lambda-abs-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ QRSRC／ESRC／RSRC**；**≠ VPIN climax（τ 水平）**；**≠ Amihud／Roll**；**≠ paused／假槓桿**。Kyle／OFI／價差×r 格已耗盡。  
※ 族名鎖定 **`vpin-return-crosscorr-htf`** — 等量桶 VPIN τ=|Σs|/ΣV（BUCKET_BARS=5；前向填充）與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → VpircFade／With／Both。  
期望≠保證。

上游：kyle-lambda-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；λ×|r| 有淡化但 n_is／邊牆；Kyle λ×{r,|r|}＋OFI×{r,|r|}＋價差×r 格完）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `vpin-return-crosscorr-htf`（VPINRC：VPINRC_WIN=24；BUCKET_BARS=5；lag-1 centered cross-corr of volume-bucket VPIN τ × r；|ρ|≥CLIMAX_MULT·mean 後淡化 → VpircFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`vpin-abs-return-crosscorr-htf`（VPIN τ×|r|；≠ VPINRC／VPIN climax；≠ KLARC／OFIRC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle λ×{r,|r|}／OFI×{r,|r|}／假槓桿；≠ KLRC／KLARC／OFIRC／OFIARC／QRSRC／ESRC／RSRC／VPIN climax／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×21；`e_oos_nonpos`×18；`is_ratio`×6；`oos_keep`×1。

近失：XAU H1 VpircWith（n_is=73；e_is≈+0.210；e_oos≈+0.432；is_ratio 牆）。最佳 n_is≈78（XAG H1；邊非正）。

診斷（凍結 knob、唔改閘）：
- **機制有真實 VPIN τ×r 互相關＋淡化**（geom 過閘；≠ OFIRC／KLRC；≠ VPIN 水平 climax；≠ Amihud）。
- 失敗主因＝n_is≪100（最佳≈78）＋邊／is_ratio。**唔**改閘／knob。Kyle／OFI／價差×r＋VPIN×r 格完。

讀法：機制＝等量桶知情流毒性（VPIN τ）與滯後有號 mid 回報互相關；≠ τ 水平高潮、≠ 固定窗 OFI、≠ Kyle λ。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。VPIN τ×r 有結構但樣本／邊牆。下一最短非同構＝**`vpin-abs-return-crosscorr-htf`**（VPIN τ×|r|）。

---

## 3）證據

- `research/evidence/thick_edge_vpin_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/vpin_return_crosscorr_htf_v1.py`／`vpin_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/vpin-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/261（stack on #260）
- 手交 ts_hk：`2026-12-11 04:18:00`
