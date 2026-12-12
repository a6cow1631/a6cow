# quote-oc-mid-touch-entropy-proxy-shock-htf — Track2 Q2FF

整理時間：2026-12-12 08:06（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2ff-quote-oc-mid-touch-entropy-proxy-shock-htf-a730` · PR #938  
Tip SHA：`76b3e6e8`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #934 QOATE：PRESCREEN_FAIL 0／6（best proxy ~0.0484%/d 未准入）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **3／6** → 升满 24 |
| 預篩命中 | EURUSD H1 QocmteClear n_is=58 e_is=+0.0746；XAUUSD H1 QocmteFail n_is=226 e_is=+0.0680；XAUUSD H1 QocmteBoth n_is=245 e_is=+0.0627 |
| 過閘 | **2／24** |
| 過閘格 | XAUUSD H1 QocmteFail n_is=226 e_is=+0.0680 e_oos=+0.0639；XAUUSD H1 QocmteBoth n_is=245 e_is=+0.0627 e_oos=+0.0636 |
| 狀態 | `THICK_EDGE_QOCMTEHTF_PASS_BELOW_0P61` |
| 最佳日率代理 | ≈**0.0476%/日**（XAUUSD H1 QocmteBoth，is_stable_passer_proxy）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
有過閘但日率代理遠低於 0.61%；≠QOATE/#934 ≠QMTE bar-mid ≠QME/#879；唔假槓桿；唔放寬閘。  
下一：`quote-range-reentry-proxy-shock-htf`。

## Evidence
`research/evidence/thick_edge_quote_oc_mid_touch_entropy_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qocmte_seal_run.log`
