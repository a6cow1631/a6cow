# MarketEdgeRegulator（MER）v1 smoke — superseded by v2

整理時間：2026-12-12 00:05（香港時間 UTC+8）  
**ENABLE=false**；禁假槓桿；可宣稱維持 **PTISRC ≈0.2782%/日**（本層唔抬邊）。

> **v2 準確優先口徑**（DecisionRecord＋校準對照 OPTIMIZE）見  
> `docs/market-edge-regulator-2026-12-12.md`。

## 一句

交易大腦主線：用 EHL／EDSG／SURV／session／regime 訊號，動態調**已密封真邊**袖嘅開關／權重／風險預算——淡則縮停、有效則在 ≤1.0 內加重；唔靠假槓桿，唔鑄新日率。

## 契約

| | |
|---|---|
| **輸入** | 已密封袖書（claimable PTISRC + gated sleeves）+ `MerSignals`（HL／EDSG／SURV／session／rolling_edge） |
| **輸出** | `switches`（on/off）、`weights`、`edge_budget_mult`∈[0.25,1.0]、PRBA `alloc` |
| **紅線** | ENABLE=false；唔 mint／sum day-rate；budget mult ≤1；本層唔 `claimable_upgraded` |
| **Hooks** | EHL←rolling_edge；EDSG←action；SURV←event+scale；REBA←classify；PRBA←caps |

### Regime → 行為

| Regime | 預算 | 開關 |
|---|---|---|
| `STALE_SHRINK` / `UNDERWATER_SHRINK` | 縮 | research off；claimable 留 on |
| `AGING_CAUTION` | 輕縮 | claimable 加重 ask |
| `FRESH_ALLOW` | 向 1.0 回復 | 可略加重有密封率嘅 research |
| `NEUTRAL_HOLD` | 持 | 名義 |

## 密封煙測

```text
python lib/a6research/scripts/run_market_edge_regulator_smoke_v1.py
python -m unittest a6port.tests.test_market_edge_regulator
```

證據：`research/evidence/market_edge_regulator_2026_12_11/`  
實作：`lib/a6port/market_edge_regulator.py`（REBA 為 regime helper）

## 結果

| 過閘 | 日率 | 抬邊 | 下一 |
|---|---|---|---|
| smoke PASS（shrink＋claimable on＋research off） | n/a（唔鑄） | **否** | 接密封 trades replay／BrainTick；真邊鏈另 worker |
