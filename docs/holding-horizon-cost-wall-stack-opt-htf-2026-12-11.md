# 持倉期／成本牆疊優 — holding-horizon-cost-wall-stack-opt — 2026-12-11

整理時間：2026-12-11 23:24（香港時間 UTC+8）
對齊：非 bar 雲端續工（AC-427 follow-on）；地圖優先 #4  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ 重開 `holding-cost-wall-htf` 入場微變**（該族 `PASS_BELOW_0P61`）。

**族 `holding-horizon-cost-wall-stack-opt`（碼 HHSO）幾何 `NOT_ISOMORPHIC`。** 對已過閘基底袖（預設 PTISRC）只疊優持倉期／`time_stop` 相對成本牆；雲端已跑 geom；缺密封 → `BLOCKED_SELF_HOSTED`。未跑 24 格；唔宣稱 0／24。可宣稱維持 PTISRC ≈0.2782%/日。距 0.61% ≈ 2.20×。

BLOCKER：`BLOCKED_SELF_HOSTED`  
Evidence：`research/evidence/thick_edge_holding_horizon_cost_wall_stack_opt_htf_2026_12_11/`  
Run：`python lib/a6research/scripts/run_holding_horizon_cost_wall_stack_opt_htf_v1.py`

---

## 設計（第一性原理）

| 項 | 鎖死 |
|---|---|
| 輸入 | 已過閘袖訊號（`base_sleeve`＝PTISRC）；**唔**重新產生 HCW CLEAR／FAIL 入場 |
| 成本牆 | `wall_atr = max(rtc×1.5 / ATR, floor)`（只作持倉期縮放參考） |
| 模式 | `HhsoTight`（×0.5 TS）／`HhsoBase`（基準）／`HhsoWide`（×1.5 TS） |
| 基準鐘 | H1 TS=48；H4 TS=18（mid/low-frequency over cost wall） |
| 24 格 | 4 市 × H1／H4 × 3 模式；a priori；禁 OOS 調 knob |
| 閘 | 同 IS-stable；cost×1.5；oil_mass=0；唔放寬 |

## 紅線

ENABLE=false；禁假跑；禁重開 HCW 入場微變；可宣稱維持 ≈0.2782%/日；ERS／survivability 正交（本族＝出場持倉期，唔改 risk_fraction／袖權重）。


---

## 本機就緒核對（2026-12-11 香港時間 UTC+8）

Worker：DESKTOP-PKSLKH3。密封 bar＋wave **就緒**，但全屏 runner **未接線** → SCREEN_NOT_WIRED（WIRE_FAIL；唔假跑 24 格）。  
可宣稱維持 PTISRC ≈0.2782%/日；ENABLE=false。隊列喺 MLPTIS 硬停（HHSO 同樣未接線）。
