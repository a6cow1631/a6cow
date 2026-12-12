# quote-range-change-volume-share-proxy-shock-htf — Track2 Q2FM

整理時間：2026-12-12 08:23（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2fm-quote-range-change-volume-share-proxy-shock-htf-a730` · PR #962  
Tip SHA：`e1543a81`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #958 QPROS：ZERO 0／24（best proxy ~0.0391%/d 未准入）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 升满 24 |
| 預篩命中 | XAUUSD H1 QrcvsFail n_is=208 e_is=+0.0319 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_QRCVSHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳日率代理 | ≈**0.0748%/日**（XAUUSD H1 QrcvsBoth，best_positive_oos_proxy_nonpass_not_admitted；IS≪OOS）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 0／24；≠QPROS/#958 ≠QRBE/#954 ≠range-vol corr RVOLC/#771；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`（唔再串 occupation／boundary／overlap rename 或 close-path 統計）。

## Evidence
`research/evidence/thick_edge_quote_range_change_volume_share_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qrcvs_seal_run.log`
