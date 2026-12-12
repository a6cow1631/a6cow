# tick-volume-abs-change-median-time-htf — Track 1 TVACMT

整理時間：2026-12-12 16:20（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-median-time-htf-3a4a`  
Open tip：records the seal SHA below  
Screen commit：`273da9391f4639b9c2b5ff38e0cbf0a7f0e70873`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1144 TVACLS：local seal PRESCREEN_FAIL 0／6；accepted head `95c166b5308c0d68a091f553db133f1cedd73f68`
- Seal SHA `7af1191571ab6b449521db4c425cafe734cc1d04`
- Merge-base of #1144 stayed `697f02183e8bf6dcd687c8c14a2317f11dc8ae79`
- This tip merge-base equals the #1144 head. Git base equals that head.
- GitHub stack：attached above #1144, position 25 of 25. Stack object number 1120.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Late-share was not reopened. Trough-lag, peak-lag, and dir-sign-run were not reopened.
- Dir-sign-run stays a held rename of sealed #1135 stay-run. Turn-density stays closed.
- Held tips stay held, including #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- The late-share runner names tick-volume-abs-change-median-time as the next family.

## 機制
- Live series：sign(window close displacement) × first index where cumulative look-window absolute tick-volume change mass reaches half the window sum, divided by length minus one.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Median time is that half-mass index.
- Sealed #1144 is the later-half share of the same absolute changes.
- Level is the rolling mean of that median time. Floor 0.50.
- `compute_tvacmt_z_level` takes the half-mass index and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0.
- Modes：TvacmtFail／TvacmtClear／TvacmtBoth

## Rolling level
Local recheck on the sealed wave32 books. H1 resample min_children=4. The hold did not fire.
- EURUSD H1：n=8297, median ≈0.4981, std ≈0.0569, IQR ≈0.0682, near-median share ≈0.167. Not nearly constant.
- XAUUSD H1：n=8294, median ≈0.5000, std ≈0.0595, IQR ≈0.0758, near-median share ≈0.152. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.

## Neighbor hold
Local H1 unsigned level Spearman / sampled pair inversion, seed 1146. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01.
- Versus sealed #1144 ≈0.9631 / 0.0770 and ≈0.9619 / 0.0751. Cloud was ≈0.9630 / 0.0757 and ≈0.9617 / 0.0788.
- Versus the absolute-change time centroid ≈0.9728 / 0.0650 and ≈0.9666 / 0.0754. Cloud was ≈0.9727 / 0.0661 and ≈0.9664 / 0.0757.
- Versus 1 minus #1144 ≈−0.9631 / 0.9230 and ≈−0.9619 / 0.9249. Versus 1 minus the centroid ≈−0.9728 / 0.9350 and ≈−0.9666 / 0.9246.
- Versus sealed #1143 ≈−0.1923 and ≈−0.1888. Versus sealed #1142 ≈0.7034 and ≈0.7320. Versus sealed #1141 ≈0.8480 and ≈0.8245.
- Versus sealed change-size rank ≈0.7147 and ≈0.7146. Versus held #1082 ≈0.7770 and ≈0.8175. Versus volume-time centroid ≈0.7852 and ≈0.8203.
- Every named Spearman stays below 0.995. Every pair inversion stays above 0.01. The inverse and complement gates do not fire. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.

## 成績
Local rerun. Cloud PRESCREEN_FAIL is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=130 e_is=−0.0411；Clear n_is=41 e_is=+0.0473；Both n_is=140 e_is=−0.0812。XAUUSD H1 Fail n_is=109 e_is=−0.0369；Clear n_is=24 e_is=−0.2360；Both n_is=117 e_is=−0.1084。 EURUSD Clear e_is>0 but n_is=41, below the escalate gate. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVACMTHTF_PRESCREEN_FAIL` |
| 最佳非過閘 | proxy ≈**0.0700%/日** `XAUUSD-TVACMTHTF-H1-TvacmtClear-L24-M2-R48-TS48` n_is=24 e_is=−0.2360 e_oos=+0.9210 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-accel-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_median_time_htf_2026_12_12/`  
local run log：`research/evidence/_tvacmt_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false, source `local_npz_cache_force_fetch_false`. Sealed books `EURUSD_M5_6c37ad6319af.npz` and `XAUUSD_M5_d9213a8896ae.npz`.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Accel was not opened.  
PRESCREEN_FAIL does not upgrade claimable.  
Local seal finished 2026-12-12 16:20 HKT.
Seal commit：`a0ed3db84f7e30ce11b5d3e8f55adb27c6ad8671`. The following commit records this SHA. The seal commit is not moved.
