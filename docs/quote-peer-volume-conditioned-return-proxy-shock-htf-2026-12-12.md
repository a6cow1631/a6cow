# quote-peer-volume-conditioned-return-proxy-shock-htf — Track2 Q2GH

整理時間：2026-12-12 09:22（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gh-quote-peer-volume-conditioned-return-proxy-shock-htf-a730` · PR #1039  
Tip SHA：`b26e6853`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1036 QCSP：ZERO 0／24（best nonpass proxy ~0.0399%/d 未准入）；sealed `526b5600`
- #1033 維持未封。本 tip 冇取 #1033 檔案。

## 機制
- Peer tick volume aligned causally onto the traded clock
- Over WIN=24, bars split by the peer tick-volume median
- Series = mean traded return on peer-high-volume bars minus mean traded return on peer-low-volume bars, in basis points
- Peers: EURUSD←GBPUSD, GBPUSD←EURUSD, XAUUSD←XAGUSD, XAGUSD←XAUUSD
- Peer caches present under `research/evidence/wave32_nonoil_2026_12_09/bars/`
- Modes：QpvcrFail／QpvcrClear／QpvcrBoth
- Geometry assert：GEOM_OK（numpy corr warning on the opening synthetic；assert itself passed）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 升满 24 |
| 預篩命中 | XAUUSD H1 QpvcrClear n_is=62 e_is=+0.1222 |
| 過閘 | **0／24** |
| 近失 | XAUUSD H1 QpvcrClear n_is=62 e_is=+0.1222 e_oos=−0.0676；n_is<100 and OOS_decay |
| 狀態 | `THICK_EDGE_QPVCRHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳日率代理 | ≈**0.0263%/日**（GBPUSD H1 QpvcrClear，best_positive_oos_proxy_nonpass_not_admitted）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 0／24；peer-volume conditioned return ≠QCSP/#1036 ≠QCSL/#1028 ≠UVRC/#737；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`。

## Evidence
`research/evidence/thick_edge_quote_peer_volume_conditioned_return_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qpvcr_seal_run.log`
