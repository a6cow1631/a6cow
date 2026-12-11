# pastor-stambaugh-liquidity-proxy-shock-htf — Track2 Q2CG

整理時間：2026-12-12 05:11（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2cg-pastor-stambaugh-liquidity-proxy-shock-htf-a730` · PR #686  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #681 AIL：PRESCREEN_FAIL 0／6

## 修補
Scaffold `ail→psl` 誤傷 `fail`／`daily`／`failed`（KeyError `fpsl_reasons`）。密封前已還原；重跑預篩。

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔升满 24 |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_PSLHTF_PRESCREEN_FAIL` |
| 近失代理 | 0.0%/日（全部 n_is=0） |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
小樣預篩 FAIL → 唔開满 24；唔假槓桿；唔放寬閘。  
下一最短非指標：`effective-tick-proxy-shock-htf`。

## Evidence
`research/evidence/thick_edge_pastor_stambaugh_liquidity_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_psl_seal_run.log`
