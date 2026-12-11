# Session 順序風險編排 — session-order-risk-sequencer-htf — 2026-12-11

整理時間：2026-12-11 17:00（香港時間 UTC+8）  
性質：**L4 設計＋scaffold**（雲端；**未跑 24 格**）  
對齊：AC-443；父 AC-131  
**ENABLE=false**；閘唔放寬；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 一句

**SORS＝喺固定日 risk_budget$ 上按 Asia→London→NY 順序分配剩餘額度（硬頂＋後段預留）；唔做 session-range 入場、唔 mint 日率。**

---

## 0）點解唔同構／唔重開 PAUSE

| 對照 | 點解 ≠ |
|---|---|
| SESSION_RANGE_PAUSE | 嗰啲係 asia/london/ny-range *入場*；SORS 只編 risk$ |
| cross_market_schedule_shell | shell＝SESSION_PAUSED 路由；SORS＝額度編排 |
| PRBA | PRBA＝跨袖濃度；SORS＝日內時段順序 |
| RVB | RVB 要 bar／ATR；SORS 非 bar |

---

## 1）鎖死契約

| 項 | 值 |
|---|---|
| 族 | `session-order-risk-sequencer-htf`（碼 **SORS**） |
| max_slot_share | 0.45 |
| min_reserve_share | 0.10 × 剩餘時段數 |
| 日率宣稱 | **只**保留 PTISRC |
| 真屏 | 密封多時段書 → `BLOCKED_SELF_HOSTED` |

---

## 2）雲端已做

- `lib/a6port/session_order_risk_sequencer.py`
- Evidence：`research/evidence/session_order_risk_sequencer_2026_12_11/`
- 單元測：硬頂／拒重開 SESSION_RANGE

## 3）紅線

ENABLE=false；唔假跑；唔放寬閘；雙軌日率唔相加；success_claim*=false。
