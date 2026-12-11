# trade-sign-autocorr-proxy-shock-htf — Track2 Q2CO

整理時間：2026-12-12 05:34（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2co-trade-sign-autocorr-proxy-shock-htf-a730` · PR #709  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #704 GH：ZERO_FAMILY_EXHAUSTED 0／24

## 修復
Scaffold 把 `high` 誤換成 `hitsa`（`gh`→`tsa` 子串碰撞）；密封前已修回。

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 升满 24 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_TSAHTF_ZERO_FAMILY_EXHAUSTED` |
| 近失代理 | ≈0.0862%/日（唔准入；`XAUUSD-TSAHTF-H1-TsaClear`） |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
預篩命中後全族耗盡 0／24；≠#654 SFL；唔假槓桿；唔放寬閘。  
下一：`signed-volume-autocorr-proxy-shock-htf`。

## Evidence
`research/evidence/thick_edge_trade_sign_autocorr_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_tsa_seal_run.log`
