# tick-volume-abs-change-accel-htf — Track 1 TVACA

整理時間：2026-12-12 16:26（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-accel-htf-3a4a`  
Open tip：records the seal SHA below  
Screen commit：`21ad2672f33975884902574d872fbe0bbf87a1be`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1146 TVACMT：local seal PRESCREEN_FAIL 0／6；accepted head `52e41a950ae66a08e24aed1f7a63c48267125d9b`
- Seal SHA `a0ed3db84f7e30ce11b5d3e8f55adb27c6ad8671`
- Merge-base of #1146 stayed `95c166b5308c0d68a091f553db133f1cedd73f68`
- This tip merge-base equals the #1146 head. Git base equals that head.
- GitHub stack：attached above #1146, position 26 of 26. Stack object number 1120.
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
- Held expand share only asks whether the absolute change grew. Sealed #535 is the sealed tick-volume acceleration family. Sealed #1146 is the half-mass index of the same absolute changes.
- Level is the rolling mean of that share. Floor 0.55.
- `compute_tvaca_z_level` takes that share and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0.
- Modes：TvacaFail／TvacaClear／TvacaBoth

## Rolling level
Local recheck on the sealed wave32 books. H1 resample min_children=4. The hold did not fire.
- EURUSD H1：n=8297, median ≈0.5516, std ≈0.0474, IQR ≈0.0655, near-median share ≈0.182. Not nearly constant.
- XAUUSD H1：n=8294, median ≈0.5456, std ≈0.0439, IQR ≈0.0595, near-median share ≈0.200. Not nearly constant.
- Cloud probe n was 8295 and 8285. Local n matches the runner H1 resample.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.

## Neighbor hold
Local H1 unsigned level Spearman / sampled pair inversion, seed 1147. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01. Standing inverse is |Spearman| ≥0.995.
- Versus sealed #1146 ≈−0.0375 / 0.5091 and ≈−0.0351 / 0.5121. Cloud was ≈−0.0372 / 0.5128 and ≈−0.0296 / 0.5097.
- Versus sealed #1144 ≈−0.0153 / 0.5043 and ≈−0.0377 / 0.5133. Cloud was ≈−0.0146 / 0.5052 and ≈−0.0345 / 0.5112.
- Versus sealed #535 module level ≈0.0268 / 0.4929 and ≈−0.0032 / 0.5033. Cloud was ≈0.0281 / 0.4901 and ≈0.0115 / 0.4968.
- Versus a log-tick-volume second-difference level ≈0.0389 / 0.4928 and ≈0.0125 / 0.5033.
- Versus held expand share ≈−0.0117 / 0.5017 and ≈−0.0426 / 0.5174. Cloud was ≈−0.0125 / 0.5048 and ≈−0.0422 / 0.5142.
- Versus the absolute-change time centroid ≈−0.0172 / 0.5057 and ≈−0.0399 / 0.5148. Cloud was ≈−0.0164 / 0.5057 and ≈−0.0365 / 0.5119.
- Complements of the 0–1 peers also stayed inside the same gates.
- Every named Spearman stays below 0.995 and above −0.995. Every pair inversion stays above 0.01 and below 0.99. The inverse and complement gates do not fire. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.

## 成績
Local rerun. Cloud PRESCREEN_FAIL is not this seal.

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
local run log：`research/evidence/_tvaca_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false, source `local_npz_cache_force_fetch_false`. Sealed books `EURUSD_M5_6c37ad6319af.npz` and `XAUUSD_M5_d9213a8896ae.npz`.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Jerk was not opened.  
PRESCREEN_FAIL does not upgrade claimable.  
Local seal finished 2026-12-12 16:26 HKT.
Seal commit：`a3d1d9b9563bb454235bbc765624ab8fd5038d5b`. The following commit records this SHA. The seal commit is not moved.
