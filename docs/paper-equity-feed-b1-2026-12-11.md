# PaperEquityFeed（B1）紙上權益循環 — 2026-12-11

整理時間：2026-12-11 16:15（香港時間 UTC+8）  
性質：**雲端可跑 B1 紙權益循環**（**唔接真倉**；**唔假跑厚邊 24 格**）  
對齊：BrainTick 紙循環契約 · B1–B5 DryRun · ERS · 可宣稱 **PTISRC ≈0.2782%/日**  
**ENABLE=false**；AllowSend=false；期望≠保證。

## 一句

**`PaperEquityFeed` 每日：可選 MDD 壓力 → ERS.evaluate（只改 risk_budget$）→ 記錄階段 → 以 0.2782%/日複利推進；抽樣日走 B1–B5 DryRun wire。** 真倉／OrderSend／ENABLE 一律拒。

狀態：`PAPER_EQUITY_FEED_B1_COMPLETE`

---

## 0）紅線

| 紅線 | 守 |
|---|---|
| `connect_real_account=false`；拒真倉 | ✓ |
| ENABLE／AllowSend=false | ✓ |
| ERS **唔**抬密封／複利日率 | ✓ |
| 產品 W33 kpi 與 PTISRC 鏡像分欄；禁混加 | ✓ |
| 唔假跑厚邊 24 格 | ✓ |

---

## 1）循環

```text
seed ($1k default) + daily_rate (default PTISRC 0.2782%/day)
  → [day t] optional inject −40%
  → ERS.evaluate(equity, peak)   # risk_budget$ only
  → classify_stage / record
  → optional run_dryrun_wire(PaperEquitySnapshot)
  → equity *= (1 + daily_rate); peak = max(peak, equity)
```

| 設定 | 預設 |
|---|---|
| seed | $1,000（cockroach／ERS RESEARCH_40） |
| daily_rate | **0.2782%/日**（PTISRC claimable） |
| ERS | `research_1k_profile()`；scale≠日率 |
| 對照路徑 | $10k × W33 0.0846%/日（產品針誠實慢） |

---

## 2）雲端已跑

| 路徑 | 結果（摘要） |
|---|---|
| `b1_1k_ptisrc_252d` | @$1k×0.2782%×252d → 終值約 **$2.0k**；wire ENABLE=false |
| `b1_1k_mdd40_stress` | day15 −40% → HARD_STOP 閂 |
| `b1_10k_w33_control` | 產品針對照 |

Evidence：`research/evidence/paper_equity_feed_b1_2026_12_11/`  
Run：`PYTHONPATH=lib python3 lib/a6research/scripts/run_paper_equity_feed_b1_v1.py`

---

## 3）同 BrainTick／B1–B5

- 單日快照：`PaperEquitySnapshot`（wire 一 shot）  
- 循環源：`PaperEquityFeed.run_cycle(wire_each_day=True)`  
- 本機有帳戶：換 `LocalAccountEquityFeed`；本循環仍可並行做紙對照  

---

## 4）三句

1. B1 紙權益而家係完整日循環，唔只係一個靜態數。  
2. 0.2782%/日推權益；ERS 只推風險預算。  
3. 唔接真倉；ENABLE=false；唔假跑 24 格。
