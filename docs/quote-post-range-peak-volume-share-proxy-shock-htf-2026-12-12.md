# quote-post-range-peak-volume-share-proxy-shock-htf — Track2 Q2GQ

整理時間：2026-12-12 10:04（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gq-quote-post-range-peak-volume-share-proxy-shock-htf-a730` · PR #1062  
Tip SHA：`791c9786`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1061 QCDVG：ZERO 0／24（best nonpass ≈0.0260%/d 未准入）；sealed `47568abf`
- #1033 維持未封。本 tip 冇取 #1033 檔案。

## 機制
- Range = high − low. The range peak is the earliest bar in the window with the largest range
- Series = 100 × tick volume strictly after that peak / window tick volume, over WIN=24
- The peak bar itself is excluded from the numerator
- Modes：QprpvsFail／QprpvsClear／QprpvsBoth
- Wave32 bar caches present under `research/evidence/wave32_nonoil_2026_12_09/bars/` for EURUSD, GBPUSD, XAUUSD, XAGUSD
- Geometry assert：GEOM_OK（numpy corr warning on the opening synthetic；assert itself passed）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 升满 24 |
| 預篩命中 | XAUUSD H1 QprpvsFail n_is=223 e_is=+0.0153；QprpvsBoth n_is=228 e_is=+0.0315 |
| 過閘 | **0／24** |
| 近失 | XAUUSD H4 QprpvsBoth n_is=131 e_is=+0.0092 e_oos=+0.0810；e_is_knife, IS≪OOS |
| 狀態 | `THICK_EDGE_QPRPVSHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘日率代理 | ≈**0.0427%/日**（XAGUSD H4 QprpvsClear，n_is<100, e_is≤0, IS≪OOS）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 0／24，post-range-peak volume share ≠QVTC/#1024 ≠QLRS/#997；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`。

## Evidence
`research/evidence/thick_edge_quote_post_range_peak_volume_share_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qprpvs_seal_run.log`
