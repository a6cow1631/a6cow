# tick-volume-abs-change-lag3-memory-htf — Track 1 TVACL3

整理時間：2026-12-12 15:45（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-lag3-memory-htf-3a4a`  
Open tip：recorded by the following commit  
Screen commit：`cfa0afd38d6a78fea69b13f25495c5ec039a01c2`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud ZERO_FAMILY_EXHAUSTED is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1136 TVACL2：local seal PRESCREEN_FAIL 0／6；accepted head `c0e4d111dad4a075713f10d52e4d84b7f44c7325`
- Seal SHA `94b8c495bf7493892283ee95b397c5c51a81d4bd`
- Merge-base equals that #1136 head. Git base equals that head.
- GitHub stack：attach above #1136. Accepted only after the merge-base check.
- #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Held tips stay held, including stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, #1128, #1117, and #1107.

## Held before this screen
All checks used sealed wave32 H1.

- abs-change lag-1 memory held. Rolling level is not nearly constant. EURUSD median ≈0.5533, std ≈0.0902, IQR ≈0.1377. XAUUSD median ≈0.5959, std ≈0.0888, IQR ≈0.1243. Spearman versus sealed lag-1 change-size memory is 1.0 on both books, pair inversion 0.0. It is a rename of that sealed series. Versus sealed #1136 ≈0.3472 / 0.2556. No PR.
- abs-change last-rank held. Spearman versus sealed change-size rank is 1.0, inversion 0.0. No PR.
- abs-change size dispersion held. Spearman versus sealed change-size dispersion is 1.0, inversion 0.0. No PR.
- abs-change size gini held. Spearman versus sealed change-size gini is 1.0, inversion 0.0. No PR.
- abs-change above-median share held. Nearly constant: EURUSD median ≈0.4783, std ≈0.0020, IQR 0, near-median share ≈0.988. Spearman versus sealed above-median share is 1.0. No PR.
- abs-change relative size held. Spearman versus sealed relative size is 1.0, inversion 0.0. No PR.
- abs-change expand share held. Spearman versus sealed #1130 rise-share is 1.0, inversion 0.0. No PR.

## 機制
- Live series：sign(window close displacement) × lag-3 Pearson of look-window absolute tick-volume changes, mapped to (corr+1)/2.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Memory is Pearson of `|Δtv[j]|` with `|Δtv[j−3]|`.
- Sealed #1136 is the lag-2 Pearson of those same absolute changes. Sealed change-size memory is the lag-1 Pearson.
- Level is the rolling mean of that lag-3 memory. Floor 0.49. EURUSD H1 median ≈0.4914. XAUUSD H1 median ≈0.5045.
- `compute_tvacl3_z_level` correlates `|Δtv|` with the value three steps earlier. The strategy calls that series at line 579.
- Rolling level is not nearly constant. EURUSD std ≈0.0741, IQR ≈0.1038, near-median share ≈0.107. XAUUSD std ≈0.0664, IQR ≈0.0903, near-median share ≈0.121.
- H1 Spearman versus sealed #1136 ≈−0.0083 on EURUSD and ≈−0.0495 on XAUUSD.
- Versus sealed lag-1 change-size memory ≈0.0138 and ≈−0.2801. Versus #1135 ≈−0.1354 and ≈−0.1820. Versus #1133 ≈0.0815 and ≈0.0977. Versus #1134 ≈−0.1408 and ≈−0.1378.
- Versus #1130 ≈0.0593 and ≈0.0598. Versus #1131 ≈−0.1073 and ≈−0.1354. Versus #1132 ≈−0.1572 and ≈−0.1739.
- Versus sealed size dispersion ≈0.2208 and ≈−0.0305. Versus sealed size gini ≈0.1918 and ≈−0.0474.
- Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series. Screen proceeds.
- Modes：Tvacl3Fail／Tvacl3Clear／Tvacl3Both

## 成績
Cloud screen. Not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 開滿 24 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_TVACL3HTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘 | ≈**0.0652%/日** `GBPUSD-TVACL3HTF-H1-Tvacl3Fail-L24-M2-R48-TS48` n_is=97 e_is=−0.2622 e_oos=+0.2009 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-size-skew-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_lag3_memory_htf_2026_12_12/`  
cloud run log：`research/evidence/_tvacl3_prescreen_run.log`
