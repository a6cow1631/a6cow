# BrainTick 紙上契約／最小 tick 循環 — 2026-12-11

整理時間：2026-12-11 15:55（香港時間 UTC+8）  
性質：**紙上契約＋可跑循環**（雲端；**無 bar；唔假跑 24 格**）  
對齊：`docs/trading-brain-minimal-hub-s0-s5-2026-12-11.md` · W33／PTISRC · ERS · $1k cockroach  
**ENABLE=false**；AllowSend=false；期望≠保證；可宣稱研究針 **PTISRC ≈0.2782%/日**；產品核 **W33 0.0846%/日**。

## 一句

**一 tick＝一日紙倉複利（鎖死密封日率）→ ERS.evaluate → `build_brain_tick`（產品 W33 kpi）→ 加 PTISRC 鏡像欄（禁混加）→ 永不 OrderSend。** 中樞 S0–S5 只讀權益；scale 唔抬日率。

狀態：`BRAINTICK_PAPER_LOOP_CONTRACT_COMPLETE`

---

## 0）紅線

| 紅線 | 守 |
|---|---|
| ENABLE／AllowSend=false | ✓ |
| 唔假跑 24 格／唔開新邊族 | ✓ |
| 產品 kpi 密封日率＝W33；唔被 PTISRC 覆蓋 | ✓ |
| 禁 W33+PTISRC 日率相加 | ✓ |
| ERS scale ≠ 假槓桿抬邊％ | ✓ |
| `success_claim_capital_scale=false` | ✓ |
| 生產 MDD 8% 不改；$1k 應力用 RESEARCH_40 | ✓ |

---

## 1）最小循環（狀態機）

```text
[init] validate product_core_freeze → seed + ERS profile
   │
   ▼
┌─ tick day t ─────────────────────────────────────────┐
│ 1. (可選) inject MDD40 紙面壓力（僅 cockroach 路徑）   │
│ 2. ERS.evaluate(equity, peak)                        │
│ 3. build_brain_tick → stage / serving / W33 kpi      │
│ 4. enrich: claimable_ptisrc_* mirror（no sum）       │
│ 5. emit sample（首／末／升階／抽樣／HARD_STOP）         │
│ 6. equity ← equity × (1 + compound_rate)             │
│ 7. peak ← max(peak, equity)                          │
└────────────── day < max_days 則回 1 ──────────────────┘
```

| 輸入 | 來源 |
|---|---|
| `seed_path` | `w33_10k`（PROD_PROFILE；seed=$10k）｜`cockroach_1k`（RESEARCH_40+$1k） |
| `compound_track` | `w33`｜`ptisrc`（邊條日率推紙倉權益；**kpi 產品欄永遠 W33**） |
| 凍核 | `product_core_freeze`；`core_ok` 失敗即拒跑 |

| 輸出 | 含義 |
|---|---|
| `stage_id`／`serving` | S0–S5；compounding／stable_output／neither |
| `kpi.expected_daily_pnl` | 產品＝equity×W33 |
| `kpi.claimable_ptisrc_expected_daily_pnl` | 鏡像＝equity×PTISRC |
| `exec.dry_run` | 永遠 true |

---

## 2）對齊中樞／雙軌／$1k

| 對齊項 | 本循環 |
|---|---|
| S0–S5 | `classify_stage(equity)`；$1k＜$10k 仍落 S0 帶，證據標 `seed_path=cockroach_1k` |
| W33 | 產品密封欄＋可選 compound_track |
| PTISRC ≈0.2782% | 鏡像 kpi；可選 compound_track（縮短紙面爬階演示） |
| ERS | 每 tick 必經；scale 只改 risk_budget$ |
| $1k 契約 | `research_1k_profile()`；可 `inject_mdd40_at_day` 驗 HARD_STOP |

**唔做：** 把紙倉年期／升階當成 `success_claim`；唔把 252 日紙煙當密封 24 格。

---

## 3）雲端已跑路徑（紙煙）

| 路徑 | 設定 | 用途 |
|---|---|---|
| `w33_10k_year` | seed $10k；compound W33；252d | 產品針一年仍近 S0——誠實慢 |
| `cockroach_1k_ptisrc_400d` | seed $1k；compound PTISRC；400d | 細本研究針紙爬 |
| `cockroach_1k_mdd40_stress` | 第 20 日 −40% | HARD_STOP 閂鎖；serving→neither |

Evidence：`research/evidence/braintick_paper_loop_2026_12_11/`  
Run：`PYTHONPATH=lib python3 lib/a6research/scripts/run_braintick_paper_loop_v1.py`

---

## 4）本機解阻後執行序（BrainTick 段）

接中樞總序（LFS→CTCRC→…）之後：

| 步 | 動作 |
|---:|---|
| **B1** | 紙倉 loop 對照本機權益餵入（仍 DryRun） |
| **B2** | MQH `TradingBrainTick.mqh` 只鏡像；禁 OrderSend |
| **B3** | PTISRC 鏡像欄僅當袖堆疊仍可宣稱；**唔**改產品 W33 密封欄 |
| **B4** | survivability／HHSO 正交掛接——唔塞入 tick 日率 |
| **B5** | 親簽前 AllowSend=false；ENABLE 唔由 tick 打開 |

接線 scaffold（可雲端紙跑／本機換 feed）：`docs/braintick-b1b5-dryrun-wire-2026-12-11.md`

---

## 5）三句

1. Tick 循環係中樞嘅時間軸——每日只問階段、風險預算、兩句進度。  
2. 雙軌並報、唔混加；$1k 走 cockroach ERS。  
3. 無 bar 可紙跑；有 bar 先 CTCRC，再接 DryRun 真權益——全程 ENABLE=false。
