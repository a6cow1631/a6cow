# 百倍所需厚邊搜尋 — vpin-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 04:20（香港時間 UTC+8）  
Tracker：**AC-343**（父 **AC-131**；上游 vpin-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ VPINRC τ×r**；**≠ KLRC／KLARC**；**≠ OFIRC／OFIARC**；**≠ VPIN climax（τ 水平）**；**≠ Amihud／Roll**；**≠ paused／假槓桿**。  
※ 族名鎖定 **`vpin-abs-return-crosscorr-htf`** — 等量桶 VPIN τ=|Σs|/ΣV（BUCKET_BARS=5；前向填充）與 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → VpinarcFade／With／Both。  
期望≠保證。

上游：vpin-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；τ×r 有淡化但 n_is／邊牆）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `vpin-abs-return-crosscorr-htf`（VPINARC：VPINARC_WIN=24；BUCKET_BARS=5；lag-1 centered cross-corr of volume-bucket VPIN τ × |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → VpinarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`absorption-return-crosscorr-htf`（absorption-delta×r；≠ VPINARC／VPINRC／VPIN climax；≠ OFIRC／KLARC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle／OFI／VPIN×r 同構格／假槓桿；≠ VPINRC／KLRC／KLARC／OFIRC／OFIARC／VPIN climax／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×20；`e_oos_nonpos`×18；`is_ratio`×5；`oos_keep`×2；`e_is_knife`×1。

近失：XAU H1 VpinarcWith（n_is=72；e_is≈+0.289；e_oos≈+0.328 — 僅樣本牆）。最佳 n_is≈75（EUR H1；邊非正）。

診斷（凍結 knob、唔改閘）：
- **機制有真實 VPIN τ×|r| 互相關＋淡化**（geom 過閘；≠ VPINRC 有號 r；≠ OFIARC／KLARC；≠ VPIN 水平／Amihud）。
- 失敗主因＝n_is≪100（最佳≈75）＋邊非正。**唔**改閘／knob。VPIN×{r,|r|} 格完。

讀法：機制＝等量桶知情流毒性與滯後絕對 mid 回報互相關；≠ VPINRC 有號 r、≠ τ 水平高潮。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。VPIN τ×|r| 有結構但樣本／邊牆。下一最短非同構＝**`absorption-return-crosscorr-htf`**（absorption-delta×r）。

---

## 3）證據

- `research/evidence/thick_edge_vpin_abs_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/vpin_abs_return_crosscorr_htf_v1.py`／`vpin_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/vpin-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/262（stack on #261）
- 手交 ts_hk：`2026-12-11 04:20:00`
