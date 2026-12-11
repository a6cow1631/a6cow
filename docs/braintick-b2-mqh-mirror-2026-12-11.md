# BrainTick B2 MQH mirror 接線 — 2026-12-11

整理時間：2026-12-11 16:25（香港時間 UTC+8）  
性質：**B2 實作**（Python MQH twin 雲端可跑；EA header 本機 include）  
對齊：B1–B5 DryRun · `PaperEquityFeed`（≈0.2782%/日）· BrainTick 契約  
**ENABLE=false**；AllowSend=false；**唔接真倉 OrderSend**；唔假跑厚邊 24 格；期望≠保證。

## 一句

**B2＝把 B1 紙權益變成 MQH 相容 `A6BrainTick` JSON 行：Python twin 對齊 `TradingBrainTick.mqh` 公式／常數，並與 `trading_brain` 做 parity。**

狀態：`BRAINTICK_B2_MQH_MIRROR_COMPLETE`

---

## 0）紅線

| 紅線 | 守 |
|---|---|
| ENABLE／allow_send=false；掃描 MQH 禁 OrderSend | ✓ |
| 產品密封日率 W33；唔抬邊 | ✓ |
| 唔假跑厚邊 24 格 | ✓ |
| Parity：MQH twin ↔ Python stage／serving／s1／s2 | ✓ |

---

## 1）接線

```text
PaperEquityFeed.step (B1)
   → equity / hard_stop
   → mqh_build_tick  (== A6BrainBuildTick)
   → to_mqh_json     (== A6BrainTickToJson)
   → EVENTS line (cloud evidence / EA Print)
```

| 層 | 路徑 |
|---|---|
| Python twin | `lib/a6port/braintick_mqh_mirror.py` |
| EA B2 | `ea/.../Brain/BrainTickB2MqhMirror.mqh` |
| EA tick | `ea/.../Brain/TradingBrainTick.mqh` |
| DryRun B2 step | `braintick_dryrun_wire._b2_mqh_mirror` 而家 emit JSON |

---

## 2）雲端已驗

- 常數對齊 S3／S4／S5／W33  
- `$1k × 0.2782%` PaperEquityFeed ×63d → MQH JSON events；parity_ok  
- MQH 源碼無 `OrderSend(`／`ENABLE=true`  
- S4 + hard_stop → `serving=neither`；`sentence2_ready=false`

Run：

```bash
PYTHONPATH=lib python3 lib/a6research/scripts/run_braintick_b2_mqh_mirror_v1.py
PYTHONPATH=lib python3 -m unittest a6port.tests.test_braintick_mqh_mirror
```

---

## 3）本機 EA

```cpp
#include <A6PortSkel/Brain/BrainTickB2MqhMirror.mqh>
// paper_day>=0 紙對照；-1 帳戶快照
A6BrainB2MirrorReport r = A6BrainB2MirrorOnce(equity, true, false, paper_day);
Print(r.events_json);  // never OrderSend
```

---

## 4）三句

1. B2 唔開倉——只鏡像 JSON。  
2. 接 PaperEquityFeed；常數同 Python 大腦對齊。  
3. ENABLE=false；唔假跑 24 格。
