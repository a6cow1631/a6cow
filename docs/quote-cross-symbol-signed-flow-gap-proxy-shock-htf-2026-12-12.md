# quote-cross-symbol-signed-flow-gap-proxy-shock-htf — Track2 Q2GI

整理時間：2026-12-12 09:26（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gi-quote-cross-symbol-signed-flow-gap-proxy-shock-htf-a730` · PR #1043  
Tip SHA：`f319f0d0`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1039 QPVCR：ZERO 0／24（best nonpass proxy ~0.0263%/d 未准入）；sealed `01ad407b`
- #1033 維持未封。本 tip 冇取 #1033 檔案。

## 機制
- Peer high, low, and close aligned causally onto the traded clock
- Bar signed-flow share = 2 * close location − 1
- Series = mean over WIN=24 of traded signed-flow share minus peer signed-flow share
- Peers: EURUSD←GBPUSD, GBPUSD←EURUSD, XAUUSD←XAGUSD, XAGUSD←XAUUSD
- Peer caches present under `research/evidence/wave32_nonoil_2026_12_09/bars/`
- Modes：QcsfgFail／QcsfgClear／QcsfgBoth
- Geometry assert：GEOM_OK（numpy corr warning on the opening synthetic；assert itself passed）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **3／6** → 升满 24 |
| 預篩命中 | XAUUSD H1 QcsfgFail n_is=222 e_is=+0.0152；QcsfgClear n_is=63 e_is=+0.3871；QcsfgBoth n_is=245 e_is=+0.0715 |
| 過閘 | **1／24** |
| 過閘格 | XAUUSD H1 QcsfgBoth n_is=245 e_is=+0.0715 e_oos=+0.0536；passer proxy ≈**0.0408%/日** |
| 近失 | XAUUSD H1 QcsfgClear n_is=63 e_is=+0.3871 e_oos=−0.1235；n_is<100 and OOS_decay |
| 狀態 | `THICK_EDGE_QCSFGHTF_PASS_BELOW_0P61` |
| 最佳非過閘日率代理 | ≈**0.0330%/日**（EURUSD H4 QcsfgBoth，e_is≤0 and IS≪OOS）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 1／24，日率代理遠低於 0.61%/日；signed-flow gap ≠QPVCR/#1039 ≠OFI；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`。

## Evidence
`research/evidence/thick_edge_quote_cross_symbol_signed_flow_gap_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qcsfg_seal_run.log`
