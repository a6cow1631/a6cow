# tick-volume-abs-change-accel-htf — Track 1 TVACA

整理時間：2026-12-12 16:30（香港時間 UTC+8）  
Worker：cloud prescreen · Exness M5  
Branch：`cursor/tick-volume-abs-change-accel-htf-3a4a`  
Open tip：handed for the local desk seal  
Screen commit：`21ad2672f33975884902574d872fbe0bbf87a1be`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1146 TVACMT：local seal PRESCREEN_FAIL 0／6；accepted head `52e41a950ae66a08e24aed1f7a63c48267125d9b`
- Seal SHA `a0ed3db84f7e30ce11b5d3e8f55adb27c6ad8671`
- Merge-base of #1146 stayed `95c166b5308c0d68a091f553db133f1cedd73f68`
- This tip merge-base equals the #1146 head. Git base equals that head.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Median-time was not reopened. Late-share, trough-lag, peak-lag, and dir-sign-run were not reopened.
- Dir-sign-run stays a held rename of sealed #1135 stay-run. Turn-density stays closed.
- Held tips stay held, including #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- The median-time runner names tick-volume-abs-change-accel as the next family.
- Accel is the positive second-difference share of absolute tick-volume changes. It is not a rename or rescale of held expand share, sealed #535 volume acceleration, sealed #1146, or sealed #1144.

## 機制
- Live series：sign(window close displacement) × share of look-window absolute tick-volume changes whose second difference is positive.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Accel is the share of those absolute changes where `|Δtv[j]| − 2|Δtv[j−1]| + |Δtv[j−2]|` is positive.
- Held expand share only asks whether the absolute change grew. Sealed #535 is the second difference of log tick volume. Sealed #1146 is the half-mass index of the same absolute changes.
- Level is the rolling mean of that share. Floor 0.55.
- `compute_tvaca_z_level` takes that share and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0.
- Modes：TvacaFail／TvacaClear／TvacaBoth

## Rolling level
Cloud recheck on the sealed wave32 books. H1 resample. The hold did not fire.
- EURUSD H1：n=8295, median ≈0.5516, std ≈0.0475, IQR ≈0.0655, near-median share ≈0.181. Not nearly constant.
- XAUUSD H1：n=8285, median ≈0.5456, std ≈0.0439, IQR ≈0.0595, near-median share ≈0.204. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.

## Neighbor hold
Cloud H1 unsigned level Spearman / sampled pair inversion. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01.
- Versus sealed #1146 ≈−0.0372 / 0.5128 and ≈−0.0296 / 0.5097.
- Versus sealed #1144 ≈−0.0146 / 0.5052 and ≈−0.0345 / 0.5112.
- Versus the absolute-change time centroid ≈−0.0164 / 0.5057 and ≈−0.0365 / 0.5119.
- Versus held expand share ≈−0.0125 / 0.5048 and ≈−0.0422 / 0.5142.
- Versus sealed #535 volume acceleration ≈0.0281 / 0.4901 and ≈0.0115 / 0.4968.
- Versus sealed size dispersion ≈0.2060 / 0.4298 and ≈0.0998 / 0.4656.
- Versus held #1082 ≈0.0094 / 0.497 and ≈−0.0325 / 0.5106. Versus volume-time centroid ≈0.0089 / 0.4972 and ≈−0.0339 / 0.511.
- Every named Spearman stays below 0.995. Every pair inversion stays above 0.01. The inverse and complement gates do not fire. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- The alternate size form, mean absolute second difference divided by mean absolute change, also cleared the same gates. The handed family is the positive second-difference share.

## 成績
Cloud prescreen. This result is not the seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=112 e_is=−0.1106；Clear n_is=34 e_is=−0.3644；Both n_is=123 e_is=−0.1657。XAUUSD H1 Fail n_is=93 e_is=−0.0379；Clear n_is=22 e_is=−0.6072；Both n_is=96 e_is=−0.0828。 No cell has n_is≥50 and e_is>0. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVACAHTF_PRESCREEN_FAIL` |
| 最佳非過閘 | proxy ≈**0.0388%/日** `XAUUSD-TVACAHTF-H1-TvacaClear-L24-M2-R48-TS48` n_is=22 e_is=−0.6072 e_oos=+0.5527 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-jerk-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_accel_htf_2026_12_12/`  
cloud run log：`research/evidence/_tvaca_prescreen_run.log`  
Bar caches：`research/evidence/wave32_nonoil_2026_12_09/bars`, force_fetch=false, source `local_npz_cache_force_fetch_false`. Sealed books `EURUSD_M5_6c37ad6319af.npz` and `XAUUSD_M5_d9213a8896ae.npz`.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Jerk was not opened.  
PRESCREEN_FAIL does not upgrade claimable.  
Cloud prescreen finished 2026-12-12 16:30 HKT. The local desk seal has not run.
