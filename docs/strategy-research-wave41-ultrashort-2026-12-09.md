# 第四十一波 · 超短／$1000／≈3 交易日 · G0 幾何＋U5 衝量＋U6 急擴衰竭 — 2026-12-09

整理時間：2026-12-09 20:50（香港時間 UTC+8）  
Tracker：AC-139 超短高頻$1000支線  
藍圖：`docs/research-line-ultrashort-hft-1000-2026-12-09.md`  
性質：**RESEARCH_ONLY** — ≠ ENABLE、≠ 已成 3 日暴利  
**ENABLE=false**；**AllowSend=false**；**oil_mass=0**；生產 8% 不改。期望≠保證。

---

## 一句

**改機制離開放密 mean-rev：G0 寫死 3 日幾何地板（唔當過閘）；U5 M1 衝量爆發 64／64、U6 M5 急擴後衰竭 64／64 喺 a6cost×1.5 下 e_is 全負、0 過閘。測得成本下要 3 日大幅增值，幾何上仍需要未觀測到嘅厚邊。`success_claim=false`。**

---

## 成功口徑（寫死）

| 項 | 鎖 |
|---|---|
| 基數 | $1000 |
| 地平線 | ≈3 交易日（另可報 72h 鐘面） |
| 主評 | cost×1.5 路徑／中位／MDD |
| 線閘 | n_is≥300；e_is≥0.03；is_ratio≥0.60；oos_keep≥0.50；$1000 可行性 |
| 禁 | 假槓桿湊 3 日終值 |

---

## G0 幾何地板（唔當過閘）

公開算術：$(1+d)^3=M$；日期望 ≈ `n_tpd × f × e_r`（固定風險％）。

| 目標 | 每日所需 d | 例：2 單／日 × 2% 風險 → 每筆 e_r |
|---|---:|---:|
| 2×（$2000） | ≈25.99% | ≈**6.50 R** |
| 5×（$5000） | ≈71.00% | ≈**17.75 R** |
| 10×（$10000） | ≈115.4% | ≈**28.86 R** |

線閘地板 `e_is≥0.03`  alone：2% 風險下約要 **≈433 單／日** 先有機會湊 2×——同「稀疏爆發」矛盾。  
證據：`research/evidence/wave41_ultrashort_g0_geometry_floor_2026_12_09.json`（`NOT_A_GATE_PASS=true`）。

---

## cost／ATR top 集（開跑前鎖）

force_fetch=false；重用 Wave40 M1 cache。按 round-trip×1.5／ATR_med 由低到高：

**U5 top4：US30、JP225、USTEC、US500**（XAU／EUR 成本比更差，未入 U5 鎖集）。

---

## 閘結果

| 族 | 宣告 | 已掃 | 過閘 | 最佳 e_is（cost×1.5） | 中位 e_is | 族停 |
|---|---:|---:|---:|---:|---:|---|
| U5 `m1-impulse-burst` | 64 | 64 | **0** | −0.0796 | −0.148 | 是 |
| U6 `m5-range-expansion-fade` | 64 | 64 | **0** | −0.0438 | −0.097 | 是 |

U5 鎖格：trigger∈{atr,range}；K∈{48,96}；q∈{0.85,0.92}；(TS,RR)∈{(6,1.5),(12,2.5)}；max_per_day=5。  
U6 鎖格：trigger∈{range,atr}；K∈{36,72}；q∈{0.80,0.90}；(TS,RR)∈{(6,1.2),(12,1.8)}；擴張觸發後先 fade（≠ U1 常駐 mean-rev）。

無過閘 ⇒ 無 3 日路徑模擬主 claim。

---

## 成本／3 日缺口

喺測得 a6cost×1.5 下，U5／U6 最佳仍遠低於 0.03；**3 日大幅增值幾何上需要未觀測到嘅邊**——唔係槓桿不足。禁 VS&lt;1／滿倉湊終值。

`ULTRASHORT_LINE_PAUSE=true`。證據：`research/evidence/wave41_ultrashort_*`。

*完。*
