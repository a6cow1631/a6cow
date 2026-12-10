# 百倍所需厚邊搜尋 — signed-volume-abs-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 03:25（香港時間 UTC+8）  
Tracker：**AC-323**（父 **AC-131**；上游 trade-sign-return-crosscorr 耗盡後最短下一層）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ TSRC σ×r（size-blind）**；**≠ SVRC s×r（有號回報）**；**≠ UVAC／SVAC／TSA 自相關**；**≠ STAI／SVAI／VAI／TAI**；**≠ Amihud |r|/V**；**≠ Kyle／OFI／RVOL**；**≠ paused／假槓桿**；**≠ HIGHER_MOMENT_JUMP**。  
※ 族名鎖定 **`signed-volume-abs-return-crosscorr-htf`** — 簽署量 s 與絕對 mid 回報 |r| 之 lag-1 **中心化互相關**：ρ=mean((s−μ_s)(|r|_lag−μ_|r|))/√(var_s·var_|r|)；|ρ| 高潮後淡化 → SvarcFade／With／Both。  
期望≠保證。

上游：trade-sign-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；σ×r 真但 n_is／邊牆）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本層。

---

## 一句

**族 `signed-volume-abs-return-crosscorr-htf`（SVARC：SVARC_WIN=24；VOL_FLOOR=1.0；lag-1 centered cross-corr of s×|r|_lag；|ρ|≥CLIMAX_MULT·mean 後淡化 → SvarcFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱維持 ≈0.2565%/日（抬升 0）。距 0.61% ≈ **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`unsigned-volume-abs-return-crosscorr-htf`（V 與 |r| lag-1 互相關；≠ SVARC s×|r|；≠ SVRC s×r；≠ TSRC σ×r；≠ UVAC／SVAC／TSA；≠ Amihud |r|/V；≠ Kyle／OFI／RVOL）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 paused／自相關三連／SVRC／TSRC／到達率族／規模矩／報價時序／衝擊份額／假槓桿）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 可宣稱主測 | **0.2565%/日**（抬升 0） |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_oos_nonpos`×20；`e_is_nonpos`×16；`oos_keep`×8；`is_ratio`×3；`e_is_knife`×3。

近失：XAU H1 SvarcWith（n_is=66；e_is≈+0.192；e_oos≈+0.069；oos_keep≈0.360≪0.5 — 樣本牆＋OOS 衰減）；XAG H1 SvarcFade／Both（n_is=65；e_is≈+0.029 刀刃；e_oos≈−0.251）；EUR H4 SvarcFade／Both（n_is=19；e_is≈+0.039；e_oos≈−0.069）。

診斷（凍結 knob、唔改閘）：
- **機制有真實 s×|r| 互相關＋淡化**：H1 climaxes≈820–908、fade_fires≈307–432。
- SVARC 有界≈[−1,1]（EUR H1 mean≈−0.008、mean|ρ|≈0.196）；vs SVRC H1 corr≈−0.06–+0.08；vs TSRC corr≈−0.04–+0.10（近正交 — 量×波動連結 ≠ 量×方向／符號×方向）。
- 失敗主因＝n_is≪100＋邊非正／OOS 衰減＋成本×1.5。**唔**改閘／knob。

讀法：機制＝簽署量 s 與滯後絕對 mid 回報 |r| 互相關 |ρ| 高潮後淡化（vol–volatility link）；≠ SVRC s×有號 r；≠ TSRC σ×r；≠ UVAC／SVAC／TSA 自相關；≠ Amihud |r|/V；≠ Kyle／OFI／RVOL；≠ STAI／SVAI／VAI／TAI。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。自相關三連＋s×r＋σ×r＋s×|r| 互相關皆 0／24。下一最短非同構＝**`unsigned-volume-abs-return-crosscorr-htf`**（未簽署量 V 與 |r|）。

---

## 3）證據

- `research/evidence/thick_edge_signed_volume_abs_return_crosscorr_htf_2026_12_10/`
- `lib/a6research/signed_volume_abs_return_crosscorr_htf_v1.py`／`signed_volume_abs_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/signed-volume-abs-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/242
- 手交 ts_hk：`2026-12-11 03:20:12`
