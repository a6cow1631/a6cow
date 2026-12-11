# BrainTick B4 orthogonal hooks — 2026-12-11

整理時間：2026-12-11 16:45（香港時間 UTC+8）  
性質：**B4 實作**（survivability 袖權重＋HHSO 持倉地平；**禁日率寫入／加總**）  
對齊：B1–B5 DryRun · B3 PTISRC gate · survivability 設計 · HHSO scaffold  
**ENABLE=false**；唔假跑厚邊 24 格；期望≠保證。

## 一句

**B4＝正交掛鈎：改袖權重／`time_stop`，永遠唔改、唔加總 W33／PTISRC 日率。**

狀態：`BRAINTICK_B4_ORTHOGONAL_HOOKS_COMPLETE`

---

## 0）紅線

| 紅線 | 守 |
|---|---|
| 禁寫入／加總日率（W33／PTISRC／任何 sum） | ✓ |
| 產品 `sealed_daily_rate`＝W33 不變 | ✓ |
| ≠ ERS `risk_fraction`（本層＝袖權重） | ✓ |
| ≠ HCW entry reopen（HHSO 只 overlay horizon） | ✓ |
| ENABLE／AllowSend=false | ✓ |
| 唔假跑厚邊 24 格 | ✓ |

---

## 1）掛鈎

```text
equity / peak
  → survivability_reweight (MDD → scale → sleeve weights)
  → hhso_horizon (HhsoTight|Base|Wide → time_stop_bars)
  → annotate tick kpi (b4_*)
  → sealed_daily_rate untouched
```

| Hook | 行為 |
|---|---|
| **survivability_reweight** | `mdd<0.30` 名義；`0.30–0.40` 線性縮到 `min_scale=0.5`；`≥0.40` → `SURV_HARD_STOP`／`scale=0` |
| **hhso_horizon** | H1 base 48；Tight×0.5／Wide×1.5；`base_sleeve=PTISRC`；禁 HCW entry |

---

## 2）碼位

| 層 | 路徑 |
|---|---|
| Python | `lib/a6port/braintick_b4_orthogonal_hooks.py` |
| DryRun B4 | `braintick_dryrun_wire` → `apply_b4_hooks` |
| EA | `ea/.../Brain/BrainTickB4OrthogonalHooks.mqh` |
| Evidence | `research/evidence/braintick_b4_orthogonal_hooks_2026_12_11/` |

---

## 3）雲端已驗

- 名義 `$1k`：`SURV_NOMINAL`／scale=1；sealed=W33  
- MDD40（equity=600／peak=1000）：`SURV_HARD_STOP`  
- PaperEquityFeed 抽樣：全數 sealed 不變、`day_rate_touched=false`  
- HHSO H1：Tight < Base < Wide  

```bash
PYTHONPATH=lib python3 lib/a6research/scripts/run_braintick_b4_orthogonal_hooks_v1.py
PYTHONPATH=lib python3 -m unittest a6port.tests.test_braintick_b4_orthogonal_hooks
```

---

## 4）三句

1. B4 唔抬邊——只調權重／地平。  
2. 日率唔寫、唔加總；W33 密封不動。  
3. ENABLE=false；唔假跑 24 格。
