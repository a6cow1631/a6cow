# 超短支線成本缺口報告 — $1000 × ≈3 交易日 — 2026-12-09

整理時間：2026-12-09 21:05（香港時間 UTC+8）  
性質：**ULTRASHORT_LINE_PAUSE** ＋ **ULTRASHORT_3D_INFEASIBLE_UNDER_MEASURED_COST** — ≠ 十萬、≠ ENABLE、≠ 已成 3 日、≠ 放棄產品線  
藍圖：`docs/research-line-ultrashort-hft-1000-2026-12-09.md` §3 日目標  
Wave42 校準：`docs/research-line-ultrashort-demo-cost-calib-2026-12-09.md`

---

## 一句

**密集 mean-rev（U1／U4）同稀疏爆發／急擴衰竭（U5／U6）喺 a6cost×1.5 下皆未交出 IS 穩正邊。Wave42：Demo 真成本中位 ≈ a6×1.5×0.38；校準重評後最近 e_is＝0.0273 仍 <0.03。G0：稀疏 2 單／日 × 2% 要 ≈6.5R／筆先有機會 3 日 2×。喺測得零售成本下，3 日大幅增值仍需未觀測邊。`ULTRASHORT_3D_INFEASIBLE_UNDER_MEASURED_COST=true`。`success_claim=false`。**

---

## 成功口徑（寫死）

| 項 | 鎖 |
|---|---|
| 基數 | $1000 |
| 地平線 | ≈3 交易日（另可報 72h 鐘面） |
| 主評 | cost×1.5 後路徑／中位／MDD |
| 線閘 | n_is≥300；e_is≥0.03；is_ratio≥0.60；oos_keep≥0.50；$1000 可行性 |
| 禁 | 假槓桿／VS&lt;1／滿倉湊 3 日終值 |
| 紅線 | ENABLE=false；AllowSend=false；生產 8% 不改；oil_mass=0 |

---

## G0 幾何地板（唔當過閘）

| 目標 | 每日 d | 2tpd×2% → e_r／筆 | 3tpd×2% → e_r／筆 |
|---|---:|---:|---:|
| 2× | 26.0% | 6.50 R | 4.33 R |
| 5× | 71.0% | 17.8 R | 11.8 R |
| 10× | 115% | 28.9 R | 19.2 R |

線閘 `e_is=0.03` @ 2% 風險 ≈要 433 單／日湊 2× —— 同稀疏機制互斥。

---

## 定量缺口

### Wave41（稀疏爆發／急擴衰竭）

| 族 | scanned | best e_is | median e_is | n_positive | 距地板（best→0.03） |
|---|---:|---:|---:|---:|---:|
| U5 | 64 | −0.0796 | −0.148 | 0 | ≥0.110 |
| U6 | 64 | −0.0438 | −0.097 | 0 | ≥0.074 |

U5 top 集（cost／ATR）：US30、JP225、USTEC、US500。  
U6：XAU／US30／USTEC／EUR；先要 expansion 觸發先 fade。

### Wave40（密集／點差窗）

| 族 | scanned | best e_is | median e_is | n_positive | 距地板（best→0.03） |
|---|---:|---:|---:|---:|---:|
| U1 | 384 | −0.0109 | −0.379 | 0 | ≥0.041 |
| U4 | 288 | ≤0 | −0.150 | 0 | ≥0.03 |

---

## Wave42 Demo 成本校準（更新）

| 項 | 值 |
|---|---|
| 測得／(a6×1.5) 中位 | ≈0.38（五 G-DEMO 鍵皆明顯低於） |
| 校準後最佳 e_is | JP225 U1 **0.0273**（仍 <0.03） |
| 過閘 | **0** |
| 旗 | `ULTRASHORT_3D_INFEASIBLE_UNDER_MEASURED_COST=true` |

細節：`docs/research-line-ultrashort-demo-cost-calib-2026-12-09.md`；`docs/research-line-ultrashort-cost-gap-wave42-2026-12-09.md`。

---

## Wave43 JP225 近閘密封（更新）

| 項 | 值 |
|---|---|
| 鄰域 | JP225 U1 一因子 ±；declared_n=**14**（開跑前鎖） |
| 主欄 | 校準 Demo 地板；對照 a6×1.5 |
| 過閘 | **0**／14 |
| e_is≥0.03 | 3（最高 Z0.8＝0.0506；全敗 is_ratio） |
| 旗 | `ULTRASHORT_3D_INFEASIBLE_UNDER_MEASURED_COST=true` **維持** |

細節：`docs/strategy-research-wave43-jp225-near-miss-2026-12-09.md`。  
**近閘密封後仍唔過；3 日旗維持。** 唔事後加格放寬 e_is。

---

## 解讀

**喺測得零售成本（校準後）下，3 日大幅增值是否幾何上需要未觀測到嘅邊？→ 是。**  
a6×1.5 確偏嚴，但換測得地板後最佳仍欠線閘；JP225 近閘密封抬高局部 e_is 仍敗 is_ratio。G0 稀疏厚邊需求遠高過 0.03。加槓桿只放大波動／爆倉，唔製造期望。禁造假數。**唔再盲加 TA 族／唔亂掃全市。**

前序 Wave39：U2／U3 成本後全負。

`ULTRASHORT_LINE_PAUSE=true`。`ULTRASHORT_3D_INFEASIBLE_UNDER_MEASURED_COST=true`（研究旗 ≠ 放棄產品線）。  
證據：`research/evidence/wave43_jp225_u1_near_miss_2026_12_09/`（兼 wave42／41／40／39）。

*完。*
