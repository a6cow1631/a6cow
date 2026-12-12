# quote-cross-symbol-lead-proxy-shock-htf — Track2 Q2GE

整理時間：2026-12-12 09:12（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2ge-quote-cross-symbol-lead-proxy-shock-htf-a730` · PR #1028  
Tip SHA：`0cc5352a`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1024 QVTC：PRESCREEN_FAIL 0／6（best nonpass proxy ~0.1523%/d 未准入）；sealed `b4f58b46`

## 機制
- Peer close aligned causally onto the traded clock
- Series = correlation over WIN=24 of peer return at `k−1` with traded return at `k`
- Lead peers: EURUSD←GBPUSD, GBPUSD←EURUSD, XAUUSD←XAGUSD, XAGUSD←XAUUSD
- Peer caches present under `research/evidence/wave32_nonoil_2026_12_09/bars/`
- Modes：QcslFail／QcslClear／QcslBoth
- Geometry assert：GEOM_OK（numpy corr warning on the opening synthetic；assert itself passed）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **3／6** → 升满 24 |
| 預篩命中 | XAUUSD H1 QcslFail n_is=219 e_is=+0.0337；QcslClear n_is=69 e_is=+0.1345；QcslBoth n_is=243 e_is=+0.0236 |
| 過閘 | **1／24** |
| 過閘格 | XAUUSD H1 QcslFail n_is=219 e_is=+0.0337 e_oos=+0.0423；passer proxy ≈**0.0287%/日** |
| 近失 | XAUUSD H1 QcslClear n_is=69 e_is=+0.1345 e_oos=+0.2162；n_is<100 |
| 狀態 | `THICK_EDGE_QCSLHTF_PASS_BELOW_0P61` |
| 最佳非過閘日率代理 | ≈**0.0762%/日**（XAUUSD H1 QcslBoth，e_is_knife and IS≪OOS）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 1／24，日率代理遠低於 0.61%/日；cross-symbol prior-bar lead ≠QVTC/#1024 ≠cross-breadth/#513；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`。

## Evidence
`research/evidence/thick_edge_quote_cross_symbol_lead_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qcsl_seal_run.log`
