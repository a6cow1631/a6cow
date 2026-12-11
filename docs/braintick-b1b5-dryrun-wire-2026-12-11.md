# BrainTick B1–B5 DryRun 接線 — 設計／scaffold — 2026-12-11

整理時間：2026-12-11 16:05（香港時間 UTC+8）  
性質：**接線 scaffold**（雲端可跑紙權益；**本機有 bar／帳戶權益即可落地**；**唔假跑 24 格**）  
對齊：`docs/braintick-paper-loop-contract-2026-12-11.md` §4  
**ENABLE=false**；AllowSend=false；期望≠保證；可宣稱 PTISRC ≈0.2782%/日（鏡像）；產品 W33 0.0846%/日。

## 一句

**B1→B5 一條 DryRun 線：權益餵入 → MQH 鏡像 → PTISRC 鏡像閘 → 正交掛鈎 → ENABLE 閂死。** 有 bar 只換 feed，唔改紅線。

狀態：`BRAINTICK_DRYRUN_WIRE_SCAFFOLD_COMPLETE`

---

## 0）紅線

| 紅線 | 守 |
|---|---|
| ENABLE／AllowSend=false；禁 OrderSend | ✓ |
| 唔假跑 24 格 | ✓ |
| 產品 W33 密封 kpi 唔被 PTISRC 覆蓋 | ✓ |
| B4 掛鈎禁寫入日率 | ✓ |
| 閘唔放寬；期望≠保證 | ✓ |

---

## 1）五步接線

| 步 | 名 | Scaffold | 本機有 bar／帳戶 |
|---|---|---|---|
| **B1** | 權益餵入 | `PaperEquityFeed` 日循環（預設 $1k×**0.2782%/日**）／`PaperEquitySnapshot` | `LocalAccountEquityFeed` ← AccountInfo／權益快照 |
| **B2** | MQH 鏡像 | Python twin emit JSON＋`BrainTickB2MqhMirror.mqh`（見 `docs/braintick-b2-mqh-mirror-2026-12-11.md`） | 每日 `A6BrainB2MirrorOnce`／`A6BrainTickToJson`；禁 OrderSend |
| **B3** | PTISRC 鏡像閘 | `ptisrc_still_claimable` 開／關 | 袖堆疊仍可宣稱先 emit；否則 suppress |
| **B4** | 正交掛鈎 | survivability／HHSO stub；`day_rate_touched` 必拒 | 可選呼叫；唔塞入 tick 日率 |
| **B5** | ENABLE 閂 | 拒絕 enable/allow_send=true | 每 tick 強行 false |

```text
EquityFeed.snapshot
   → B1 bind
   → build_brain_tick (+ optional B3 enrich)
   → B2 MQH mirror bind
   → B4 hooks (no day-rate)
   → B5 latch ENABLE/AllowSend=false
   → DryRunWireResult
```

---

## 2）碼位

| 層 | 路徑 |
|---|---|
| Python wire | `lib/a6port/braintick_dryrun_wire.py` |
| B1 紙權益循環 | `lib/a6port/paper_equity_feed.py` · `docs/paper-equity-feed-b1-2026-12-11.md` |
| Runner | `lib/a6research/scripts/run_braintick_b1b5_dryrun_wire_v1.py` |
| MQH wire | `ea/portfolio_skeleton/Include/A6PortSkel/Brain/BrainTickDryRunWire.mqh` |
| MQH tick | `…/Brain/TradingBrainTick.mqh` |
| Evidence | `research/evidence/braintick_b1b5_dryrun_wire_2026_12_11/` |

---

## 3）雲端已驗

- 紙權益 wire → `BRAINTICK_DRYRUN_WIRE_OK`；B2 MQH 存在  
- `ptisrc_still_claimable=false` → 唔發 `claimable_ptisrc_daily_rate`  
- B4 `day_rate_touched=true` → RuntimeError  
- Local stub feed 形狀就緒（scaffold；非真帳戶）

Run：

```bash
PYTHONPATH=lib python3 lib/a6research/scripts/run_braintick_b1b5_dryrun_wire_v1.py
PYTHONPATH=lib python3 -m unittest a6port.tests.test_braintick_dryrun_wire
```

---

## 4）本機落地（有 bar 後）

1. LFS／CTCRC 等厚邊序仍按中樞總序（本接線唔替代真屏）。  
2. 把 `PaperEquityFeed` 換成真實權益快照。  
3. EA／腳本每交易日呼叫 `A6BrainDryRunWireOnce`；只記 JSON。  
4. 確認 B5：任何 ENABLE 請求被拒。  
5. 親簽前 AllowSend 仍 false。

---

## 5）三句

1. 接線＝紙循環契約嘅落地殼，唔係新邊族。  
2. 換 feed 唔換紅線。  
3. 全程 DryRun；ENABLE 唔由 tick 打開。
