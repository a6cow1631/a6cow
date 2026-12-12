# quote-close-direction-volume-gap-proxy-shock-htf — Track2 Q2GP

整理時間：2026-12-12 09:59（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2gp-quote-close-direction-volume-gap-proxy-shock-htf-a730` · PR #1061  
Tip SHA：`c1d848ad`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游
- #1060 QRDRVG：ZERO 0／24（best nonpass ≈0.1715%/d 未准入）；sealed `739fe58b`
- #1033 維持未封。本 tip 冇取 #1033 檔案。

## 機制
- Close-up bar: close exceeds the prior close. Close-down bar: close is below the prior close
- Series = 100 × (mean tick volume on close-up bars − mean tick volume on close-down bars) / the mean of those two averages, over WIN=24
- Skip a bar whose close is unchanged. Require at least 4 bars on each side
- Modes：QcdvgFail／QcdvgClear／QcdvgBoth
- Wave32 bar caches present under `research/evidence/wave32_nonoil_2026_12_09/bars/` for EURUSD, GBPUSD, XAUUSD, XAGUSD
- Geometry assert：GEOM_OK（numpy corr warning on the opening synthetic；assert itself passed）

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 升满 24 |
| 預篩命中 | XAUUSD H1 QcdvgFail n_is=222 e_is=+0.0053；QcdvgBoth n_is=241 e_is=+0.0523 |
| 過閘 | **0／24** |
| 近失 | GBPUSD H1 QcdvgClear n_is=49 e_is=+0.3059 e_oos=+0.0056；n_is<100, OOS_decay |
| 狀態 | `THICK_EDGE_QCDVGHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘日率代理 | ≈**0.0260%/日**（XAUUSD H1 QcdvgClear，n_is<100, e_is≤0, IS≪OOS）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

## 結論
IS-stable 0／24，close-direction volume gap ≠QRDRVG/#1060 ≠QVDRG/#1059；唔假槓桿；唔放寬閘。  
下一：`next-class-chosen-at-seal`。

## Evidence
`research/evidence/thick_edge_quote_close_direction_volume_gap_proxy_shock_htf_2026_12_12/`  
run log：`research/evidence/_qcdvg_seal_run.log`
