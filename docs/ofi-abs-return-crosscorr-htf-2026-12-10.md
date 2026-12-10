# 百倍所需厚邊搜尋 — ofi-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 04:14（香港時間 UTC+8）  
Tracker：**AC-340**（父 **AC-131**；上游 ofi-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ OFIRC OFI×r**；**≠ KLRC／QRSRC／ESRC／RSRC**；**≠ Kyle intensity**；**≠ OFI climax**；**≠ SVARC／Amihud／Roll**；**≠ paused／假槓桿**。  
※ 族名鎖定 **`ofi-abs-return-crosscorr-htf`** — 滾動 OFI=Σs/ΣV（OFI_LOOK=12）與 |r| 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → OfiarcFade／With／Both。  
期望≠保證。

上游：ofi-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；OFI×r 有淡化但 n_is／邊牆）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `ofi-abs-return-crosscorr-htf`（OFIARC：OFIARC_WIN=24；OFI_LOOK=12；lag-1 centered cross-corr of OFI=Σs/ΣV × |r|；|ρ|≥CLIMAX_MULT·mean 後淡化 → OfiarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`kyle-lambda-abs-return-crosscorr-htf`（Kyle λ×|r|；≠ OFIARC／KLRC／OFIRC；≠ Amihud）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／報價同構／價差×r／Kyle λ×r／OFI×r 同構格／假槓桿；≠ OFIRC／KLRC／QRSRC／ESRC／RSRC／Kyle intensity／OFI climax／SVARC／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_oos_nonpos`×19；`e_is_nonpos`×16；`oos_keep`×4；`is_ratio`×3；`e_is_knife`×1。

近失：XAU H1 OfiarcWith（n_is=79；e_is≈+0.195；e_oos≈+0.460；is_ratio 牆）。最佳 n_is≈87（XAG H1；邊非正）。GBP H4 Fade 僅 n_is=18（邊正）。

診斷（凍結 knob、唔改閘）：
- **機制有真實 OFI×|r| 互相關＋淡化**（geom 過閘；≠ OFIRC 有號 r；≠ KLRC／SVARC；≠ OFI 水平／Amihud）。
- 失敗主因＝n_is≪100（最佳≈87）＋邊／is_ratio。**唔**改閘／knob。OFI×{r,|r|} 格完。

讀法：機制＝滾動訂單流失衡與滯後絕對 mid 回報互相關；≠ OFIRC 有號 r、≠ Kyle λ。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。OFI×|r| 有結構但樣本／邊牆。下一最短非同構＝**`kyle-lambda-abs-return-crosscorr-htf`**（Kyle λ×|r|）。

---

## 3）證據

- `research/evidence/thick_edge_ofi_abs_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/ofi_abs_return_crosscorr_htf_v1.py`／`ofi_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/ofi-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/259（stack on #258）
- 手交 ts_hk：`2026-12-11 04:14:00`
