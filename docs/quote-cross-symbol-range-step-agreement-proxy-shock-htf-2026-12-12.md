# quote-cross-symbol-range-step-agreement-proxy-shock-htf — Track2 Q2GK

整理時間：2026-12-12 09:32（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gk-quote-cross-symbol-range-step-agreement-proxy-shock-htf-a730` · PR #1051  
Tip SHA：`7a60eea3`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1047 QCSRD：PRESCREEN_FAIL 0／6（best nonpass ≈0.00219%/d 未准入）；sealed `bdfe9fac`
- #1033 維持未封。本 tip 冇取 #1033 檔案。

## 機制
- Peer high and low aligned causally onto the traded clock
- Relative range = (high − low) / mid
- Range step = sign of the change in relative range versus the prior bar
- Series = mean over WIN=24 of 1 when the peer range step and the traded range step have the same sign, else 0
- Peers: EURUSD←GBPUSD, GBPUSD←EURUSD, XAUUSD←XAGUSD, XAGUSD←XAUUSD
- Peer caches present under `research/evidence/wave32_nonoil_2026_12_09/bars/`
- Modes：QcsraFail／QcsraClear／QcsraBoth
- Geometry assert：GEOM_OK（numpy corr warning on the opening synthetic；assert itself passed）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 升满 24 |
| 預篩命中 | XAUUSD H1 QcsraFail n_is=227 e_is=+0.1260；QcsraBoth n_is=250 e_is=+0.0935 |
| 過閘 | **0／24** |
| 近失 | XAUUSD H1 QcsraFail n_is=227 e_is=+0.1260 e_oos=−0.0181；OOS_decay |
| 狀態 | `THICK_EDGE_QCSRAHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘日率代理 | ≈**0.0292%/日**（GBPUSD H4 QcsraBoth，e_is≤0 and IS≪OOS）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 0／24，range-step agreement ≠Q2FZ ≠QCSRD/#1047；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`。

## Evidence
`research/evidence/thick_edge_quote_cross_symbol_range_step_agreement_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qcsra_seal_run.log`
