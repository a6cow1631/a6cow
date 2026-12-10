# 百倍所需厚邊搜尋 — unsigned-volume-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 03:35（香港時間 UTC+8）  
Tracker：**AC-326**（父 **AC-131**；上游 trade-sign-abs-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ TSARC σ×|r|**；**≠ UVARC V×|r|**；**≠ SVARC s×|r|**；**≠ SVRC s×r**；**≠ TSRC σ×有號 r**；**≠ UVAC／SVAC／TSA 自相關**；**≠ Amihud |r|/V**；**≠ Kyle／OFI／RVOL**；**≠ paused／假槓桿**；**≠ HIGHER_MOMENT_JUMP**。  
※ 族名鎖定 **`unsigned-volume-return-crosscorr-htf`** — 無號量 V 與有號 mid 回報 r 之 lag-1 **中心化互相關**（sign-blind volume×direction）；|ρ| 高潮後淡化 → UvrcFade／With／Both。  
期望≠保證。

上游：trade-sign-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；σ×|r| 真但 n_is／邊牆）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `unsigned-volume-return-crosscorr-htf`（UVRC：UVRC_WIN=24；VOL_FLOOR=1.0；lag-1 centered cross-corr of unsigned V×signed r_lag；sign-blind volume–direction；|ρ|≥CLIMAX_MULT·mean 後淡化 → UvrcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`trade-arrival-return-crosscorr-htf`（到達率與有號 r lag-1 互相關；≠ UVRC V×r；≠ TAI／STAI／SVAI／VAI 強度高潮；≠ TSARC／UVARC／SVARC／SVRC／TSRC；≠ UVAC／SVAC／TSA；≠ Amihud／Kyle／OFI／RVOL）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／自相關三連／SVRC／TSRC／SVARC／UVARC／TSARC／到達率族／規模矩／報價時序／衝擊份額／假槓桿）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×20；`e_oos_nonpos`×17；`is_ratio`×5；`oos_keep`×1。

近失：XAU H4 UvrcWith（n_is=18；e_is≈+0.037；e_oos≈+0.126；is_ratio≈0.294；oos_keep≈3.41 — 樣本牆＋IS≪OOS）；XAU H4 UvrcFade／Both 僅 n_is 牆（e 雙正、is_ratio≈0.66）。

診斷（凍結 knob、唔改閘）：
- **機制有真實 V×signed-r 互相關＋淡化**：H1 climaxes≈791–851、fade_fires≈176–305。
- UVRC 有界≈[−1,1]（EUR H1 mean≈−0.001、mean|ρ|≈0.247）；vs UVARC／SVRC／SVARC／TSRC／TSARC H1 corr≈−0.12–+0.14（近正交 — V×有號 r ≠ V×|r|／s×r／σ×r／σ×|r|）。
- 失敗主因＝n_is≪100＋邊非正／OOS 不穩＋成本×1.5。**唔**改閘／knob。

讀法：機制＝無號成交量與滯後有號 mid 回報互相關 |ρ| 高潮後淡化；≠ UVARC V×|r|；≠ SVRC s×r；≠ TSARC σ×|r|；≠ TSRC σ×r；≠ SVARC s×|r|；≠ UVAC／SVAC／TSA；≠ Amihud |r|/V。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。自相關三連＋s×r＋σ×r＋s×|r|＋V×|r|＋σ×|r|＋V×r 皆 0／24 — 量／符號 × 有號／絕對回報 互相關格陣已掃完。下一最短非同構＝**`trade-arrival-return-crosscorr-htf`**（到達率×有號 r）。

---

## 3）證據

- `research/evidence/thick_edge_unsigned_volume_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/unsigned_volume_return_crosscorr_htf_v1.py`／`unsigned_volume_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/unsigned-volume-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/245
- 手交 ts_hk：`2026-12-11 03:30:51`
