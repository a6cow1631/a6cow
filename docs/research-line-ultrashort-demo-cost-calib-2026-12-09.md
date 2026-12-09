# 超短支線 · Wave42 Demo 成本校準 — 2026-12-09

整理時間：2026-12-09 21:05（香港時間 UTC+8）  
性質：**RESEARCH_ONLY 成本校準** — ≠ ENABLE、≠ 已成 3 日、≠ 放棄產品線  
對齊：`docs/research-line-ultrashort-hft-1000-2026-12-09.md`；缺口 Wave41  
帳：Exness Demo Trial5／277892818（`trade_mode=0`）

---

## 一句

**G-DEMO／歷史成交顯示真成本明顯低於 a6cost×1.5（中位比 ≈0.38）；用校準成本地板重評 Wave40／41 最佳候選後 e_is 有抬升，但無一達 ≥0.03。寫死 `ULTRASHORT_3D_INFEASIBLE_UNDER_MEASURED_COST=true`（研究旗）。`success_claim=false`。**

---

## 紅線（本輪）

| 項 | 狀態 |
|---|---|
| ENABLE／AllowSend | **false／false** |
| 真金 | **無**（Demo） |
| 寫 EVENTS | **無** |
| 生產 8% | **不改** |
| oil_mass | **0** |
| 新開補證單 | **無**（只讀 ledger≈10＋MT5 history≈138＋即時 tick） |
| 假 3 日終值 | **無** |

---

## 1）測得 vs a6cost

來源：`lib/a6demo/state/g_demo_ledger.json` 五線各 1 來回；MT5 history_deals；即時 bid／ask。  
佣金／fee 實觀＝0；滑價 adverse med≈0（USTEC 開倉曾有利成交，唔當滑價地板）。

| 鍵 | 測得 RT（價） | a6 RT | a6×1.5 | 測得／(a6×1.5) | 即時點差 |
|---|---:|---:|---:|---:|---:|
| EURUSD | 0.000060 | 0.000080 | 0.000120 | **0.50** | 0.000060 |
| XAUUSD | 0.200 | 0.500† | 0.750 | **0.27** | 0.200 |
| XAGUSD | 0.017 | 0.030 | 0.045 | **0.38** | 0.017 |
| US30 | 1.30‡ | 2.30 | 3.45 | **0.29** | 1.30 |
| USTEC | 1.90 | 2.40 | 3.60 | **0.53** | 0.90 |

† XAU a6 含舊 slip floor 0.13（ASSUMPTION／舊針）；Demo 測得 slip≈0。  
‡ US30 以 max(成交價差, 即時點差) 作校準地板。  
**中位比 measured／(a6×1.5) ≈ 0.38 → 明顯低於 a6cost×1.5。**

JP225／US500：無本輪成交；用即時 tick 作校準代理（標 `live_tick_only_no_fill`）。

---

## 2）校準成本重評（唔放寬 e_is 閘）

方法：只換 a6cost 符號點差／滑價地板（`spread_p90` 釘住測得）；重跑 Wave40／41 最佳細胞；主報 **stress=1.0×校準**（測得地板）；另報 stress=1.5×校準作敏感度。線閘仍 `e_is≥0.03`。

| 候選 | 基線 e_is（a6×1.5） | 校準×1.0 e_is | ≥0.03？ |
|---|---:|---:|---|
| JP225 U1 M1-MR | −0.0109 | **+0.0273** | 否（刀口） |
| XAUUSD U4 SAS | −0.0291 | +0.0043 | 否 |
| US30 U6 fade | −0.0521 | +0.0140 | 否 |
| XAUUSD U6 fade | −0.0438 | −0.0105 | 否 |
| US500 U5 impulse | −0.0796 | −0.0313 | 否 |

**無候選翻正過閘。** 最近：JP225 U1＝0.0273（仍欠 ≥0.03；且 is_ratio 不合格）。

---

## 3）3 日旗

```
ULTRASHORT_3D_INFEASIBLE_UNDER_MEASURED_COST = true
```

含義（寫死）：**喺測得零售 Demo 成本下，Wave39–41 已掃超短族最佳路徑仍未交出 e_is≥0.03；3 日大幅增值仍需未觀測到嘅邊。**  
≠ 放棄產品線；≠ ENABLE；≠ 造假終值。  
G0 仍成立：稀疏 ≈2 單／日 ×2% 要 ≈6.5R／筆先有機會 3 日 2×。

---

## 證據

| 檔 | 路徑 |
|---|---|
| rollup | `research/evidence/wave42_ultrashort_demo_cost_calib_2026_12_09/wave42_rollup.json` |
| probe | `…/probe_summary.json` |
| reeval | `…/reeval_summary.json` |
| history | `…/mt5_history_deals.json` |

---

## 下一步（唔再盲加 TA 族）

成本校準已關閉「a6×1.5 是否過嚴」疑問：**過嚴有限；邊仍不夠。** 超短 3 日衝高喺測得成本下幾何鎖死，直至出現**未觀測機制／場地**（非再堆同族格點）。

*完。*
