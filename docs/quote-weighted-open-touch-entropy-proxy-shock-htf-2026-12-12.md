# quote-weighted-open-touch-entropy-proxy-shock-htf — Track2 Q2FD

整理時間：2026-12-12 08:03（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2fd-quote-weighted-open-touch-entropy-proxy-shock-htf-a730` · PR #931  
Tip SHA：`7cac7925`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #929 QWCTE：PRESCREEN_FAIL 0／6（best proxy ~0.0210%/d 未准入）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **3／6** → 升满 24 |
| 預篩命中 | EURUSD H1 QwoteClear n_is=61 e_is=+0.0344；XAUUSD H1 QwoteFail n_is=223 e_is=+0.0176；XAUUSD H1 QwoteBoth n_is=247 e_is=+0.0730 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_QWOTEHTF_ZERO_FAMILY_EXHAUSTED` |
| 近失代理 | ≈**0.0963%/日**（XAGUSD H1 QwoteClear，IS≪OOS 未過閘）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
族耗盡 ZERO；≠QWCTE/#929 ≠QTTE/#926 ≠QME/#879；唔假槓桿；唔放寬閘。  
下一：`quote-ohlc-average-touch-entropy-proxy-shock-htf`。

## Evidence
`research/evidence/thick_edge_quote_weighted_open_touch_entropy_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qwote_seal_run.log`
