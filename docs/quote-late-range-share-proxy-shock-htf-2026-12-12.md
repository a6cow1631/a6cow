# quote-late-range-share-proxy-shock-htf — Track2 Q2FY

整理時間：2026-12-12 08:50（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2fy-quote-late-range-share-proxy-shock-htf-a730` · PR #997  
Tip SHA：`5eb04990`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #994 QVRS：ZERO 0／24（best nonpass proxy ~0.0128%/d 未准入）

## Live distinctness vs QVRS
H1 from wave32 M5, WIN=24, live series scale:
| 符號 | Pearson corr | mean abs |
|---|---|---|
| EURUSD | 0.052190 | 0.110285 |
| XAUUSD | 0.068564 | 0.087020 |
兩符號 |corr| 遠低於 0.8；mean abs 明顯高於 0.051，先過異構成檢查再密封。

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 升满 24 |
| 預篩命中 | XAUUSD H1 QlrsBoth n_is=236 e_is=+0.0409 |
| 過閘 | **0／24** |
| 近失 | XAUUSD H1 QlrsBoth n_is=236 e_is=+0.0409 e_oos=−0.0262；OOS_decay |
| 狀態 | `THICK_EDGE_QLRSHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳日率代理 | ≈**0.0412%/日**（XAGUSD H1 QlrsClear，best_positive_oos_proxy_nonpass_not_admitted）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 0／24；≠QVRS/#994（live H1 corr/mean abs 已報）；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`。

## Evidence
`research/evidence/thick_edge_quote_late_range_share_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qlrs_seal_run.log`
