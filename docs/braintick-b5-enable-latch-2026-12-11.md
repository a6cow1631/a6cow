# BrainTick B5 ENABLE latch — 2026-12-11

整理時間：2026-12-11 16:55（香港時間 UTC+8）  
性質：**B5 實作**（硬閂 ENABLE／AllowSend／OrderSend；**唔真開倉**）  
對齊：B1–B5 DryRun 骨架收口 · 可宣稱 PTISRC ≈0.2782%/日（研究鏡像）  
**ENABLE=false**；唔假跑厚邊 24 格；期望≠保證。

## 一句

**B5＝每 tick 硬閂：ENABLE／AllowSend／OrderSend 全 false；親簽記錄≠自動開倉。**

狀態：`BRAINTICK_B5_ENABLE_LATCH_COMPLETE`  
骨架：`BRAINTICK_B1B5_SKELETON_COMPLETE`

---

## 0）紅線

| 紅線 | 守 |
|---|---|
| ENABLE／AllowSend／order_send 永遠 false | ✓ |
| 注入解鎖企圖 → 拒＋強制回 false | ✓ |
| 親簽（parent_signed）≠ auto OrderSend | ✓ |
| dry_run 永遠 true | ✓ |
| 唔假跑厚邊 24 格 | ✓ |
| 可宣稱 ≈0.2782%/日 只係研究鏡像，唔係 ENABLE 匙 | ✓ |

---

## 1）閂邏輯

```text
any tick (even if ENABLE/AllowSend injected true)
  → detect unlock attempt
  → force ENABLE=false / AllowSend=false / order_send=false / dry_run=true
  → record b5_latched + rejected_fields
  → live_trading_opened = false  (even if parent_signed)
```

| 狀態 | 行為 |
|---|---|
| 預設 | latch；reason=`b5_hard_latch_pre_parent_signoff` |
| 解鎖注入 | `unlock_attempt_rejected=true`；欄位仍 false |
| `parent_signed=true` | 只記旗；**唔**開倉 |

---

## 2）碼位

| 層 | 路徑 |
|---|---|
| Python | `lib/a6port/braintick_b5_enable_latch.py` |
| DryRun B5 | `braintick_dryrun_wire` → `apply_b5_latch` |
| EA | `ea/.../Brain/BrainTickB5EnableLatch.mqh` |
| Evidence | `research/evidence/braintick_b5_enable_latch_2026_12_11/` |

---

## 3）B1–B5 骨架收口

| 步 | 狀態 |
|---|---|
| B1 PaperEquityFeed | ✓ |
| B2 MQH mirror | ✓ |
| B3 PTISRC gate ≈0.2782%/日 | ✓ |
| B4 orthogonal hooks（禁日率） | ✓ |
| B5 ENABLE latch | ✓ |

本機有 bar／帳戶後只換 feed；紅線唔變。真開倉要親簽**後**另路徑——唔喺本 latch 內。

---

## 4）雲端已驗

- 紙權益抽樣：全 ENABLE／AllowSend／order_send=false  
- 注入 ENABLE=true → 拒＋強制 false  
- `parent_signed=true` → 仍 `live_trading_opened=false`  

```bash
PYTHONPATH=lib python3 lib/a6research/scripts/run_braintick_b5_enable_latch_v1.py
PYTHONPATH=lib python3 -m unittest a6port.tests.test_braintick_b5_enable_latch
```

---

## 5）三句

1. B5 唔開倉——硬閂。  
2. 親簽唔等於 OrderSend。  
3. B1–B5 骨架收口；ENABLE=false；唔假跑 24 格。
