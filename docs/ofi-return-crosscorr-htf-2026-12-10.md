# 百倍所需厚邊搜尋 — ofi-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 04:12（香港時間 UTC+8）  
Tracker：**AC-339**（父 **AC-131**；上游 kyle-lambda-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ KLRC λ×r**；**≠ QRSRC／ESRC／RSRC**；**≠ Kyle intensity climax**；**≠ OFI climax（水平）**；**≠ TSRC／SVRC**；**≠ Amihud／Roll**；**≠ paused／假槓桿**。價差×r＋Kyle λ×r 格已耗盡。  
※ 族名鎖定 **`ofi-return-crosscorr-htf`** — 滾動 OFI=Σs/ΣV（OFI_LOOK=12）與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → OfircFade／With／Both。  
期望≠保證。

上游：kyle-lambda-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；λ×r 有淡化但 n_is／邊牆）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `ofi-return-crosscorr-htf`（OFIRC：OFIRC_WIN=24；OFI_LOOK=12；lag-1 centered cross-corr of OFI=Σs/ΣV × r；|ρ|≥CLIMAX_MULT·mean 後淡化 → OfircFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`ofi-abs-return-crosscorr-htf`（OFI×|r|；≠ OFIRC／KLRC；≠ OFI climax；≠ QRSRC／ESRC／RSRC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／κ／ι／δ 報價同構格／價差×r／Kyle λ×r 同構格／假槓桿；≠ KLRC／QRSRC／ESRC／RSRC／Kyle intensity／OFI climax／TSRC／SVRC／Amihud／Roll）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×20；`e_oos_nonpos`×12；`is_ratio`×10；`oos_keep`×2。

近失：XAU H4 OfircFade（n_is=19；e_is≈+0.440；e_oos≈+0.098；oos_keep 牆）。最佳 n_is≈68（XAU H1；邊非正）。

診斷（凍結 knob、唔改閘）：
- **機制有真實 OFI×r 互相關＋淡化**（geom 過閘；≠ KLRC／QRSRC／TSRC；≠ OFI 水平 climax；≠ Amihud）。
- 失敗主因＝n_is≪100（最佳≈68）＋邊非正／is_ratio。**唔**改閘／knob。價差×r＋Kyle λ×r＋OFI×r 格完。

讀法：機制＝滾動訂單流失衡（CLV 有號量比）與滯後有號 mid 回報互相關；≠ OFI 水平高潮、≠ Kyle λ、≠ 價差寬度族。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。OFI×r 有結構但樣本／邊牆。下一最短非同構＝**`ofi-abs-return-crosscorr-htf`**（OFI×|r|）。

---

## 3）證據

- `research/evidence/thick_edge_ofi_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/ofi_return_crosscorr_htf_v1.py`／`ofi_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/ofi-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/258（stack on #257）
- 手交 ts_hk：`2026-12-11 04:12:00`
