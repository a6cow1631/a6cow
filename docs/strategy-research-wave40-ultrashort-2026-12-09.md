# 第四十波 · 超短／$1000／≈3 交易日 · M1 補庫＋U1 重開＋U4 — 2026-12-09

整理時間：2026-12-09 20:42（香港時間 UTC+8）  
Tracker：AC-139 超短高頻$1000支線  
藍圖：`docs/research-line-ultrashort-hft-1000-2026-12-09.md`（§3 日目標已寫死）  
性質：**RESEARCH_ONLY** — ≠ ENABLE、≠ 已成 3 日暴利  
**ENABLE=false**；**AllowSend=false**；**oil_mass=0**；生產 8% 不改。期望≠保證。

---

## 一句

**M1 真 bar 已由 Exness-MT5Trial5 建庫（12 非油主掃）；U1 384／384 成本後 e_is 全負；U4 spread-aware-scalp 288／288 同樣 0 過閘。對齊 $1000 × ≈3 交易日成功口徑：無成本後正邊 ⇒ 無誠實 3 日終值。`success_claim=false`。槓桿唔能當邊。**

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

## M1 cache

| 項 | 值 |
|---|---|
| 來源 | MT5_LIVE_COPY_RATES_CHUNKED · Exness-MT5Trial5 · login 27\*\*\*\*\*18 |
| 標的 | 12 非油（EUR／GBP／AUD／CHF／CAD／EURJPY／XAU／XAG／US30／USTEC／US500／JP225） |
| 每標 | 100000 M1 bars |
| 日期窗（例 EURUSD） | 2026-09-02 → 2026-12-09 UTC |
| 建庫 | 一次 `force_fetch=True` 種子 |
| 其後掃 | **force_fetch=false** |
| 假造 bar | **無** |

Manifest：`research/evidence/wave40_ultrashort_m1_cache_2026_12_09/m1_cache_manifest.json`

---

## 閘結果

| 族 | 宣告 | 已掃 | 過閘 | 最佳 e_is（cost×1.5） | 族停 |
|---|---:|---:|---:|---:|---|
| U1 `m1-micro-meanrev` | 384 | 384 | **0** | −0.0109（距地板 +0.041） | 是 |
| U4 `spread-aware-scalp` | 288 | 288 | **0** | ≤0（無正邊） | 是 |

U2／U3 舊格**未改**（Wave39 已耗盡）。

U4 鎖死格：spread_mult ∈ {0.75, 1.0, 1.25} × a6cost 中位；session ∈ {london_ny, ny_overlap}；TF ∈ {M1, M5}；N12；TS∈{4,8}；RR1.0。

---

## 成本缺口（對齊 3 日）

- U1：中位 e_is ≈ −0.38；**零**正樣本；要抬到 ≥0.03 至少再補 ~0.041（相對最佳）——實際中位缺口遠大。  
- U4：收窄點差窗唔夠救；多數仍負／零。  
- **3 日幾何**：無 e_is≥0.03 ⇒ 唔談 $1000→大幅增值終值；禁 VS&lt;1／滿倉湊數。  

證據：`research/evidence/wave40_ultrashort_*`；rollup／cost_gap JSON。

*完。*
