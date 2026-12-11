# MarketEdgeRegulator v2 — 準確優先／可校準／可重放

整理時間：2026-12-12 00:20（香港時間 UTC+8）  
**ENABLE=false**；禁假槓桿；可宣稱維持 **PTISRC ≈0.2782%/日**（本層唔抬 claimable）。

## 一句

高階市況邊調節器：每步 `DecisionRecord`（輸入→特徵→公式項→輸出＋hash）可重放；`MerPolicy` 可校準；密封對照量 **OPTIMIZE／PRESERVE** 同 **false_shrink／false_widen**。

## 契約（準確）

| 欄 | 內容 |
|---|---|
| 輸入 | 多袖密封書 + `MerSignals`（EHL／rolling_edge、EDSG、SURV、session、edge_proxy；session 唔鎖死） |
| 特徵 | `hl_score`、`surv_score`、`edge_score`、派生 `regime`（全寫入 ledger） |
| 公式 | `clip(prior × hl_score × surv_score + recover_if_fresh, min, max)`；`max≤1` |
| 輸出 | switches／weights／`edge_budget_mult`／PRBA alloc |
| 證據 | 每步 `decision_id = sha256(inputs+features+terms+outputs)`；同輸入必同 id |

## 靈活

- 多袖／多 `risk_budget$`／多 session（袖可宣告 `sessions` 白名單）
- `MerPolicy` 旋鈕：`min_budget_mult`、`recover_step`、`hl_suppress_score_floor`、HL warn/suppress…
- 校準：密封對照 grid，最大化 score（MDD 改善 − 終值缺口 − 誤縮 − 誤放）

## 密封對照達標門檻

| 門檻 | 值 |
|---|---|
| max MDD | MER **嚴格優於** no-MER |
| equity_ratio | ≥ 0.90（OPTIMIZE 要求終值亦優） |
| false_shrink_rate | ≤ 0.25（FRESH＋正 R 卻縮） |
| false_widen_rate | ≤ 0.15（STALE＋負 R 卻闊） |
| 假槓桿／mint 日率 | 禁 |

## 結果（本機密封）

| 過閘 | 抬 claimable | 證據 |
|---|---|---|
| **OPTIMIZE_EDGE PASS** | **否**（維持 ≈0.2782%/日） | eqRatio≈1.164；ΔmaxMDD≈−0.137；fs≈0.054；fw=0 |

政策：`mer_cal_min0.55_rec0.4_fl0.55`  
證據：`research/evidence/market_edge_regulator_contrast_2026_12_12/`  
跑：`python lib/a6research/scripts/run_mer_sealed_contrast_v1.py`
