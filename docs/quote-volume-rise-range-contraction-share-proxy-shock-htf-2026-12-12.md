# quote-volume-rise-range-contraction-share-proxy-shock-htf — Track2 Q2GL

整理時間：2026-12-12 09:37（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gl-quote-volume-rise-range-contraction-share-proxy-shock-htf-a730` · PR #1055  
Tip SHA：`24bb2041`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1051 QCSRA：ZERO 0／24（best nonpass ≈0.0292%/d 未准入）；sealed `be73be19`
- #1033 維持未封。本 tip 冇取 #1033 檔案。

## 機制
- A bar is a joint event when tick volume exceeds the prior bar and high−low is smaller than the prior bar
- Series = mean over WIN=24 of 1 on a joint-event bar, else 0
- Modes：QvrrcFail／QvrrcClear／QvrrcBoth
- Wave32 bar caches present under `research/evidence/wave32_nonoil_2026_12_09/bars/` for EURUSD, GBPUSD, XAUUSD, XAGUSD
- Geometry assert：GEOM_OK（numpy corr warning on the opening synthetic；assert itself passed）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 升满 24 |
| 預篩命中 | XAUUSD H1 QvrrcFail n_is=231 e_is=+0.1077；QvrrcBoth n_is=256 e_is=+0.0606 |
| 過閘 | **0／24** |
| 近失 | XAUUSD H1 QvrrcFail n_is=231 e_is=+0.1077 e_oos=−0.0482；OOS_decay |
| 狀態 | `THICK_EDGE_QVRRCHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘日率代理 | ≈**0.0409%/日**（EURUSD H4 QvrrcClear，n_is=18，e_is=−0.3799）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 0／24，volume-rise range-contraction share ≠QVRS/#994 ≠QRCVS/#962；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`。

## Evidence
`research/evidence/thick_edge_quote_volume_rise_range_contraction_share_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qvrrc_seal_run.log`
