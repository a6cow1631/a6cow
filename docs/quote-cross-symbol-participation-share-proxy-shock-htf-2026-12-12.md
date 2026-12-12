# quote-cross-symbol-participation-share-proxy-shock-htf — Track2 Q2GG

整理時間：2026-12-12 09:18（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gg-quote-cross-symbol-participation-share-proxy-shock-htf-a730` · PR #1036  
Tip SHA：`5fae4478`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1028 QCSL：PASS_BELOW_0P61 1／24（passer ≈0.0287%/d，best nonpass ≈0.0762%/d，均未准入）；sealed `15cffa86`
- #1033 未交封：仍係 one-bar peer-lead template。本 tip 冇取 #1033 檔案。

## 機制
- Peer tick volume aligned causally onto the traded clock
- Series = mean over WIN=24 of traded tick volume / (traded tick volume + peer tick volume) on the same bar
- No lag
- Peers: EURUSD←GBPUSD, GBPUSD←EURUSD, XAUUSD←XAGUSD, XAGUSD←XAUUSD
- Peer caches present under `research/evidence/wave32_nonoil_2026_12_09/bars/`
- Modes：QcspFail／QcspClear／QcspBoth
- Geometry assert：GEOM_OK（numpy corr warning on the opening synthetic；assert itself passed）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 升满 24 |
| 預篩命中 | XAUUSD H1 QcspFail n_is=214 e_is=+0.0669；QcspBoth n_is=240 e_is=+0.0074 |
| 過閘 | **0／24** |
| 近失 | XAUUSD H4 QcspBoth n_is=131 e_is=+0.0101 e_oos=+0.0116；e_is_knife |
| 狀態 | `THICK_EDGE_QCSPHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳日率代理 | ≈**0.0399%/日**（XAGUSD H1 QcspFail，best_positive_oos_proxy_nonpass_not_admitted）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 0／24；same-bar participation share ≠QCSL/#1028 ≠QVRS/#994；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`。

## Evidence
`research/evidence/thick_edge_quote_cross_symbol_participation_share_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qcsp_seal_run.log`
