# quote-range-change-per-volume-change-proxy-shock-htf — Track2 Q2GM

整理時間：2026-12-12 09:42（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gm-quote-range-change-per-volume-change-proxy-shock-htf-a730` · PR #1058  
Tip SHA：`afa89b7a`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1055 QVRRC：ZERO 0／24（best nonpass ≈0.0409%/d 未准入）；sealed `8ac3fc4c`
- #1033 維持未封。本 tip 冇取 #1033 檔案。

## 機制
- Range step = (range − prior range) / prior range
- Volume step = (tick volume − prior tick volume) / prior tick volume
- Bar value = range step / volume step, clipped to [-8, 8], when the absolute volume step is at least 0.05
- Series = mean of those bar values over WIN=24
- Modes：QrcpvcFail／QrcpvcClear／QrcpvcBoth
- Wave32 bar caches present under `research/evidence/wave32_nonoil_2026_12_09/bars/` for EURUSD, GBPUSD, XAUUSD, XAGUSD
- Geometry assert：GEOM_OK（numpy corr warning on the opening synthetic；assert itself passed）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **4／6** → 升满 24 |
| 預篩命中 | EURUSD H1 QrcpvcClear n_is=59 e_is=+0.0522；XAUUSD H1 QrcpvcFail n_is=223 e_is=+0.1312；QrcpvcClear n_is=56 e_is=+0.0174；QrcpvcBoth n_is=251 e_is=+0.0834 |
| 過閘 | **0／24** |
| 近失 | XAUUSD H4 QrcpvcBoth n_is=148 e_is=+0.0670 e_oos=+0.0142；OOS_decay oos_keep=0.212 |
| 狀態 | `THICK_EDGE_QRCPVCHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘日率代理 | ≈**0.0915%/日**（XAGUSD H1 QrcpvcFail，e_is≤0 and IS≪OOS）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 0／24，range-change per volume-change ≠QVRRC/#1055 ≠RVOLC/#771；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`。

## Evidence
`research/evidence/thick_edge_quote_range_change_per_volume_change_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qrcpvc_seal_run.log`
