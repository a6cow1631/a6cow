# BrainTick B3 PTISRC gate — 2026-12-11

整理時間：2026-12-11 16:35（香港時間 UTC+8）  
性質：**B3 實作**（可宣稱 ≈**0.2782%/日** 鏡像閘）  
對齊：B1–B5 DryRun · PaperEquityFeed · B2 MQH · 可宣稱 PTISRC  
**ENABLE=false**；唔假跑厚邊 24 格；期望≠保證。

## 一句

**B3＝研究 PTISRC 鏡像開關：仍可宣稱先 emit；否則 suppress。產品 W33 密封 kpi 永遠唔被覆蓋、唔同 PTISRC 相加。**

狀態：`BRAINTICK_B3_PTISRC_GATE_COMPLETE`

---

## 0）紅線

| 紅線 | 守 |
|---|---|
| `sealed_daily_rate`＝W33；禁 PTISRC 覆寫 | ✓ |
| 禁 W33+PTISRC 日率／日利相加 | ✓ |
| ENABLE／AllowSend=false | ✓ |
| 唔假跑厚邊 24 格 | ✓ |
| claimable 漂移拒 emit | ✓ |

---

## 1）閘邏輯

```text
still_claimable ∧ mirror_enabled ∧ rate≈PTISRC
  → emit claimable_ptisrc_* kpi（鏡像）
else
  → suppress；標 ptisrc_mirror_suppressed
product sealed_daily_rate / expected_daily_pnl 永遠 W33
```

| 狀態 | `PtisrcClaimState` |
|---|---|
| 預設 | `still_claimable=true`；`PASS_BELOW_0P61`；rate＝0.002782… |
| 關閉 | `still_claimable=false` → 全數 suppress |

---

## 2）碼位

| 層 | 路徑 |
|---|---|
| Python | `lib/a6port/braintick_b3_ptisrc_gate.py` |
| DryRun B3 | `braintick_dryrun_wire` → `apply_b3_gate` |
| EA | `ea/.../Brain/BrainTickB3PtisrcGate.mqh` |
| Evidence | `research/evidence/braintick_b3_ptisrc_gate_2026_12_11/` |

---

## 3）雲端已驗

- 預設 emit：`$1k` 紙權益 → `claimable_ptisrc_daily_rate≈0.2782%/日`；W33 sealed 不變  
- suppress 路徑：無 claimable key  
- 髒 sealed（誤寫成 PTISRC）→ 閘內復原 W33  
- PaperEquityFeed 抽樣：emit 全 true／suppress 全 true  

```bash
PYTHONPATH=lib python3 lib/a6research/scripts/run_braintick_b3_ptisrc_gate_v1.py
PYTHONPATH=lib python3 -m unittest a6port.tests.test_braintick_b3_ptisrc_gate
```

---

## 4）三句

1. 0.2782% 係研究鏡像針，唔係產品 ENABLE。  
2. 閘只決定報唔報鏡像——唔改 W33。  
3. ENABLE=false；唔假跑 24 格。
