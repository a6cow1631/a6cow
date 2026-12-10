# Wave46 · 日賺 $1000 幾何＋多市 24h＋厚邊 — 2026-12-09

整理時間：2026-12-09 21:35（香港時間 UTC+8）  
性質：**RESEARCH_ONLY** — ENABLE=false；AllowSend=false；唔寫 EVENTS；oil_mass=0；生產 8% 不改  
成功口徑：**$1000 本金 · 一日利潤約 $1000 · 24h 高頻 · regime-robust**（期望≠保證）

---

## 一句

**G1 寫死：測得最佳邊下日利潤≈$10.4，差目標≈96×。U7 0／27、U8 0／32 線閘；0 可持續 24h。旗 `ULTRASHORT_1K_PER_DAY_INFEASIBLE_UNDER_MEASURED_EDGE`。`success_claim=false`。**

---

## 紅線遵守

| 項 | 狀態 |
|---|---|
| ENABLE / AllowSend | false |
| 生產 8% | 不改 |
| oil_mass | 0 |
| 線閘 | 不放寬（n≥300；e≥0.03；is_ratio≥0.60；oos_keep≥0.50） |
| 假槓桿／滿倉／VS&lt;1 | 禁；U7 用 session 接力順序風險，唔多市同時滿 f |
| 主評成本 | calib Demo；a6×1.5 對照 |
| Regime | thirds／vol／session 預先宣告；單一 regime ≠ 可持續 |

---

## G1 幾何（先鎖；唔當過閘）

模型：`(1+f·e)^(tpd)=2`；f=2%；日賺 $1000＠本金 $1000。

| 量 | 值 |
|---|---|
| Wave45 測得最佳 e | ≈0.0834 |
| 測得 tpd | ≈6.2 |
| 隱含日利潤 | ≈**$10.4** |
| 要達標＠同樣 tpd 需 e | ≈**5.92 R／筆**（≈測得×71） |
| 要達標＠同樣 e 需 tpd | ≈**416 單／日**（≈測得×67） |
| 樂觀 3-session 接力 | ≈**$31.5／日**（仍差≈32×） |

證據：`research/evidence/wave46_1k_per_day_2026_12_09/g1_geometry_1k_per_day.json`

---

## U7 `multi-symbol-24h-harvest`

開跑前鎖市表：

| Session | Hours (UTC) | Symbols | max/day |
|---|---|---|---|
| ASIA | 0–8 | JP225, AUDUSD, EURJPY | 6 |
| LONDON | 7–16 | EURUSD, GBPUSD, XAUUSD | 6 |
| NY | 13–21 | US30, USTEC, US500 | 6 |

- declared_n=27；風險模式=`session_relay_sequential`（順序用 f=2%，唔 concurrent 疊倉）  
- 結果：**線閘 0／27**；regime 可持續 0  
- 近失：JP225 ASIA e_is 最高≈0.105、trade-bucket regime=true，但 n_is=294＜300 且 oos_keep≪0.50 → 唔過線閘、唔算可持續  
- 其餘非油市 calib e 多數大幅為負（成本殺邊）

---

## U8 `thick-edge-asymmetric`

- 小網：JP225／XAUUSD／US30／USTEC；RR∈{2.5,3.0}；mpd∈{2,3}；TS∈{8,12}  
- declared_n=32  
- 結果：**線閘 0／32**；regime 可持續 0  
- 最佳 XAUUSD e_is≈0.067 但 e_oos 負、唔 robust——抬 RR／稀疏**未**抬到可過閘嘅厚邊

---

## Regime 約束

切法預先寫死於 `regime_robustness_lock.json`。  
只喺單一 regime 有邊 → `single_regime_only`；**唔算可持續 24h 收割**。

---

## 結論

| 項 | 值 |
|---|---|
| success_claim | **false** |
| 旗 | `ULTRASHORT_1K_PER_DAY_INFEASIBLE_UNDER_MEASURED_EDGE` |
| 距 $1000／日 | 測得世界 ≈**96×**；樂觀接力仍 ≈**32×** |
| Wave45 3 日對照 | 最佳≈$1031（唔當日賺 $1000） |

證據根：`research/evidence/wave46_1k_per_day_2026_12_09/`
