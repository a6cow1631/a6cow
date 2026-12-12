# quote-range-direction-volume-gap-proxy-shock-htf — Track2 Q2GO

整理時間：2026-12-12 09:55（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2go-quote-range-direction-volume-gap-proxy-shock-htf-a730` · PR #1060  
Tip SHA：`6f1d5807`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1059 QVDRG：PASS_BELOW 1／24（passer XAUUSD H4 QvdrgFail ≈0.0281%/d 未准入）；sealed `fa4e032f`
- #1033 維持未封。本 tip 冇取 #1033 檔案。

## 機制
- Range = high − low
- Range-expansion bar: range exceeds the prior bar. Range-contraction bar: range is below the prior bar
- Series = 100 × (mean tick volume on range-expansion bars − mean tick volume on range-contraction bars) / the mean of those two averages, over WIN=24
- Skip a bar whose range is unchanged. Require at least 4 bars on each side
- Modes：QrdrvgFail／QrdrvgClear／QrdrvgBoth
- Wave32 bar caches present under `research/evidence/wave32_nonoil_2026_12_09/bars/` for EURUSD, GBPUSD, XAUUSD, XAGUSD
- Geometry assert：GEOM_OK（numpy corr warning on the opening synthetic；assert itself passed）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 升满 24 |
| 預篩命中 | EURUSD H1 QrdrvgClear n_is=54 e_is=+0.2892 |
| 過閘 | **0／24** |
| 近失 | EURUSD H1 QrdrvgClear n_is=54 e_is=+0.2892 e_oos=−0.1415；n_is<100, e_oos≤0, OOS_decay |
| 狀態 | `THICK_EDGE_QRDRVGHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘日率代理 | ≈**0.1715%/日**（XAUUSD H4 QrdrvgBoth，e_is≤0 and IS≪OOS）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 0／24，range-direction volume gap ≠QRCVS/#962 ≠QVDRG/#1059；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`。

## Evidence
`research/evidence/thick_edge_quote_range_direction_volume_gap_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qrdrvg_seal_run.log`
