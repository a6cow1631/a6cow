# 百倍所需厚邊搜尋 — trade-sign-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 03:32（香港時間 UTC+8）  
Tracker：**AC-325**（父 **AC-131**；上游 unsigned-volume-abs-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ UVARC V×|r|**；**≠ SVARC s×|r|（量級加權）**；**≠ SVRC s×r**；**≠ TSRC σ×有號 r**；**≠ UVAC／SVAC／TSA 自相關**；**≠ Amihud |r|/V**；**≠ Kyle／OFI／RVOL**；**≠ paused／假槓桿**；**≠ HIGHER_MOMENT_JUMP**。  
※ 族名鎖定 **`trade-sign-abs-return-crosscorr-htf`** — 成交符號 σ=sign(s) 與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**（size-blind）；|ρ| 高潮後淡化 → TsarcFade／With／Both。  
期望≠保證。

上游：unsigned-volume-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；V×|r| 真但 n_is／邊牆）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `trade-sign-abs-return-crosscorr-htf`（TSARC：TSARC_WIN=24；VOL_FLOOR=1.0；lag-1 centered cross-corr of σ=sign(s)×|r|_lag；size-blind；|ρ|≥CLIMAX_MULT·mean 後淡化 → TsarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`unsigned-volume-return-crosscorr-htf`（V 與有號 r lag-1 互相關；≠ TSARC σ×|r|；≠ UVARC V×|r|；≠ SVARC／SVRC／TSRC；≠ UVAC／SVAC／TSA；≠ Amihud |r|/V；≠ Kyle／OFI／RVOL）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／自相關三連／SVRC／TSRC／SVARC／UVARC／到達率族／規模矩／報價時序／衝擊份額／假槓桿）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×17；`e_oos_nonpos`×15；`is_ratio`×8；`oos_keep`×4。

近失：XAU H1 TsarcFade（n_is=82；e_is≈+0.058；e_oos≈+0.213；oos_keep≈3.64 — 樣本牆＋IS≪OOS）；同格接近 n_is=100 但仍未過。

診斷（凍結 knob、唔改閘）：
- **機制有真實 σ×|r| 互相關＋淡化**：H1 climaxes≈770–939、fade_fires≈318–386。
- TSARC 有界≈[−1,1]（EUR H1 mean≈−0.003、mean|ρ|≈0.174）；vs SVARC H1 corr≈0.78–0.83（相關但 size-poison 路徑可分）；vs UVARC corr≈−0.05–+0.01（近正交）。
- 失敗主因＝n_is≪100＋邊非正／OOS 不穩＋成本×1.5。**唔**改閘／knob。

讀法：機制＝成交符號（忽略量級）與滯後絕對 mid 回報 |r| 互相關 |ρ| 高潮後淡化；≠ SVARC 量級加權 s×|r|；≠ UVARC V×|r|；≠ TSRC σ×有號 r；≠ SVRC s×r；≠ UVAC／SVAC／TSA；≠ Amihud |r|/V。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。自相關三連＋s×r＋σ×r＋s×|r|＋V×|r|＋σ×|r| 皆 0／24。下一最短非同構＝**`unsigned-volume-return-crosscorr-htf`**（V×有號 r）。

---

## 3）證據

- `research/evidence/thick_edge_trade_sign_abs_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/trade_sign_abs_return_crosscorr_htf_v1.py`／`trade_sign_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/trade-sign-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/244
- 手交 ts_hk：`2026-12-11 03:26:50`
