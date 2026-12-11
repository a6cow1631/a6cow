# REBA — Regime helper（市況邊調節器底層）

整理時間：2026-12-12 00:05（香港時間 UTC+8）  
**ENABLE=false**；禁假槓桿；可宣稱維持 **PTISRC ≈0.2782%/日**（本層唔抬邊）。

> 交易大腦主面＝**MarketEdgeRegulator（MER）** → 見 `docs/market-edge-regulator-2026-12-11.md`。  
> REBA 只係 regime→asks／budget-mult helper，由 MER 消費。

## 一句

把「識市＋跟市調邊」寫成可測契約：EHL／EDSG／SURV／session → 分類 regime → 調 sleeve asks + `edge_budget_mult`（淡則縮、有效則在 ≤1.0 內加重／回復），再交 PRBA 封頂。

## 契約

| 輸入 | 來源 | 作用 |
|---|---|---|
| `half_life_days` | EHL | 老化／陳舊診斷 |
| `edsg_action` | EDSG | `PASS_THROUGH`／`WARN`／`SUPPRESS_EMIT` |
| `surv_event` | SURV | `SURV_NOMINAL`／`SCALE_DOWN`／`HARD_STOP`／`RECOVERY` |
| `session` | session token | 診斷標籤（本煙不改日率） |
| `edge_proxy_recent` | 診斷 R | 新鮮／正邊 proxy（≠ claimable） |

| 輸出 | 約束 |
|---|---|
| `regime` | `STALE_SHRINK`／`UNDERWATER_SHRINK`／`AGING_CAUTION`／`FRESH_ALLOW`／`NEUTRAL_HOLD` |
| `edge_budget_mult` | ∈ `[0.25, 1.0]`；**永不 >1**（禁假槓桿） |
| adapted `SleeveBudgetAsk` | 淡→加重 claimable、縮 research；有效→略加重 research |
| PRBA `alloc` | 沿用 max 0.50／min 0.10 |

## 正交

- ≠ ERS 單一 `risk_fraction`
- ≠ EDSG 熄燈（REBA 繼續 emit 但縮預算）
- ≠ EHL 純診斷（REBA 消費 HL）
- ≠ SURV 自身重權（REBA 折 SURV 事件入 budget）
- ≠ 假日率／疊加日率

## 煙測

```text
python lib/a6research/scripts/run_regime_edge_budget_adaptive_smoke_v1.py
```

證據：`research/evidence/regime_edge_budget_adaptive_2026_12_11/`  
單元：`lib/a6port/tests/test_regime_edge_budget_adaptive.py`

## 結果

| 過閘 | 日率 | 抬邊 | 下一 |
|---|---|---|---|
| smoke PASS（契約） | n/a（唔鑄日率） | 否 | 真邊鏈繼續 PXA；REBA 可接密封 trades replay |
