# quote-volume-direction-range-gap-proxy-shock-htf — Track2 Q2GN

整理時間：2026-12-12 09:50（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gn-quote-volume-direction-range-gap-proxy-shock-htf-a730` · PR #1059  
Tip SHA：`4552fb53`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1058 QRCPVC：ZERO 0／24（best nonpass ≈0.0915%/d 未准入）；sealed `f5e2f80f`
- #1033 維持未封。本 tip 冇取 #1033 檔案。

## 機制
- Relative range = (high − low) / mid
- Volume-up bar: tick volume exceeds the prior bar. Volume-down bar: tick volume is below the prior bar
- Series = 10000 × (mean relative range on volume-up bars − mean relative range on volume-down bars) over WIN=24
- Skip a bar whose tick volume is unchanged. Require at least 4 bars on each side
- Modes：QvdrgFail／QvdrgClear／QvdrgBoth
- Wave32 bar caches present under `research/evidence/wave32_nonoil_2026_12_09/bars/` for EURUSD, GBPUSD, XAUUSD, XAGUSD
- Geometry assert：GEOM_OK（numpy corr warning on the opening synthetic；assert itself passed）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 升满 24 |
| 預篩命中 | XAUUSD H1 QvdrgFail n_is=222 e_is=+0.0317；QvdrgClear n_is=57 e_is=+0.0674 |
| 過閘 | **1／24** |
| 過閘格 | XAUUSD H4 QvdrgFail n_is=139 e_is=+0.0962 e_oos=+0.0688；日率代理 ≈0.0281%/日 |
| 近失 | XAUUSD H4 QvdrgBoth n_is=155 e_is=+0.1008 e_oos=+0.0068；OOS_decay oos_keep=0.067 |
| 狀態 | `THICK_EDGE_QVDRGHTF_PASS_BELOW_0P61` |
| 最佳非過閘日率代理 | ≈**0.0409%/日**（GBPUSD H1 QvdrgFail，e_is≤0 and IS≪OOS）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 1／24，quote-volume-direction-range-gap ≠QRCPVC/#1058 ≠QVRRC/#1055；過閘日率遠低於 0.61%/日；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`。

## Evidence
`research/evidence/thick_edge_quote_volume_direction_range_gap_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qvdrg_seal_run.log`
