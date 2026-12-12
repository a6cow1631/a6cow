# quote-cross-symbol-range-dominance-proxy-shock-htf — Track2 Q2GJ

整理時間：2026-12-12 09:29（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gj-quote-cross-symbol-range-dominance-proxy-shock-htf-a730` · PR #1047  
Tip SHA：`5c793ef6`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1043 QCSFG：PASS_BELOW_0P61 1／24（passer XAUUSD H1 QcsfgBoth ≈0.0408%/d；best nonpass ≈0.0330%/d 未准入）；sealed `d98b80e7`
- #1033 維持未封。本 tip 冇取 #1033 檔案。

## 機制
- Peer high and low aligned causally onto the traded clock
- Relative range = (high − low) / mid
- Series = mean over WIN=24 of 1 when peer relative range exceeds traded relative range, else 0
- Peers: EURUSD←GBPUSD, GBPUSD←EURUSD, XAUUSD←XAGUSD, XAGUSD←XAUUSD
- Peer caches present under `research/evidence/wave32_nonoil_2026_12_09/bars/`
- Modes：QcsrdFail／QcsrdClear／QcsrdBoth
- Geometry assert：GEOM_OK（numpy corr warning on the opening synthetic；assert itself passed）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 過閘 | **0／6**（declared 24；skipped remaining cells） |
| 狀態 | `THICK_EDGE_QCSRDHTF_PRQCSRDREEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.00219%/日**（XAUUSD H1 QcsrdClear，n_is=20，e_is=−0.1978）≪0.61% |
| 近失 | EURUSD H1 QcsrdFail n_is=224 e_is=−0.2077 e_oos=−0.0439 |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
預篩 0／6，range dominance ≠RNGAC/#758 ≠QCSFG/#1043；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`。

## Evidence
`research/evidence/thick_edge_quote_cross_symbol_range_dominance_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qcsrd_seal_run.log`
