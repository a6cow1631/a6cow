# quote-extreme-bar-volume-share-proxy-shock-htf — Track2 Q2FT

整理時間：2026-12-12 08:37（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2ft-quote-extreme-bar-volume-share-proxy-shock-htf-a730` · PR #981  
Tip SHA：`4d458139`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #978 QBRL：ZERO 0／24（best proxy ~0.0332%/d 未准入）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 升满 24 |
| 預篩命中 | XAUUSD H1 QebvsFail n_is=224 e_is=+0.0504；XAUUSD H1 QebvsBoth n_is=231 e_is=+0.0281 |
| 過閘 | **1／24** |
| 過閘格 | XAUUSD H1 QebvsFail n_is=224 e_is=+0.0504 e_oos=+0.0353 |
| 狀態 | `THICK_EDGE_QEBVSHTF_PASS_BELOW_0P61` |
| 最佳日率代理 | ≈**0.0238%/日**（XAUUSD H1 QebvsFail，is_stable_passer_proxy）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 1／24；≠QBRL/#978 ≠QVHR/#975；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`（唔再串 body/range lag、body/range geometry 或 clock-hour volume rename）。

## Evidence
`research/evidence/thick_edge_quote_extreme_bar_volume_share_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qebvs_seal_run.log`
