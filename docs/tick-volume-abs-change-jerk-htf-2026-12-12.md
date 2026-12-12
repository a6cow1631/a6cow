# tick-volume-abs-change-jerk-htf — Track 1 TVACJ

整理時間：2026-12-12 16:32（香港時間 UTC+8）  
Worker：cloud prescreen · Exness M5  
Branch：`cursor/tick-volume-abs-change-jerk-htf-3a4a`  
Open tip：handed for the local desk seal  
Screen commit：`3b7fda58d2ce1de7496126c149f58f90f486d444`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1147 TVACA：local seal PRESCREEN_FAIL 0／6；accepted head `ef822bbcb8f76a427dd9d2b12c3212a856b3cfc4`
- Seal SHA `a3d1d9b9563bb454235bbc765624ab8fd5038d5b`
- Merge-base of #1147 stayed `52e41a950ae66a08e24aed1f7a63c48267125d9b`
- This tip merge-base equals the #1147 head. Git base equals that head.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Accel was not reopened. Median-time, late-share, trough-lag, peak-lag, and dir-sign-run were not reopened.
- Dir-sign-run stays a held rename of sealed #1135 stay-run. Turn-density stays closed.
- Held tips stay held, including #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- The accel runner names tick-volume-abs-change-jerk as the next family.
- Jerk is the positive third-difference share of absolute tick-volume changes. It is not a rename or rescale of sealed #1147, held expand share, or sealed price jerk.

## 機制
- Live series：sign(window close displacement) × share of look-window absolute tick-volume changes whose third difference is positive.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Jerk is the share of those absolute changes where the change in the second difference is positive.
- Sealed #1147 is the positive second-difference share of the same absolute changes. Sealed price jerk is the acceleration of log returns.
- Level is the rolling mean of that share. Floor 0.50.
- `compute_tvacj_z_level` takes that share and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0.
- Modes：TvacjFail／TvacjClear／TvacjBoth

## Rolling level
Cloud recheck on the sealed wave32 books. H1 resample. The hold did not fire.
- EURUSD H1：n=8295, median ≈0.5042, std ≈0.0440, IQR ≈0.0604, near-median share ≈0.174. Not nearly constant.
- XAUUSD H1：n=8285, median ≈0.5125, std ≈0.0417, IQR ≈0.0542, near-median share ≈0.185. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.

## Neighbor hold
Cloud H1 unsigned level Spearman / sampled pair inversion. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01.
- Versus sealed #1147 ≈0.0058 / 0.4978 and ≈−0.0158 / 0.5054.
- Versus sealed #1146 ≈0.0375 / 0.4877 and ≈0.0779 / 0.4735.
- Versus sealed #1144 ≈0.0265 / 0.4914 and ≈0.0821 / 0.4721.
- Versus held expand share ≈−0.4500 / 0.6576 and ≈−0.4159 / 0.6447.
- Versus sealed price jerk ≈0.0318 / 0.4894 and ≈0.0859 / 0.4713.
- Versus held #1082 ≈0.0334 / 0.4887 and ≈0.0995 / 0.4662. Versus volume-time centroid ≈0.0360 / 0.4879 and ≈0.1005 / 0.4659.
- Every named Spearman stays below 0.995. Every pair inversion stays above 0.01. The inverse and complement gates do not fire. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- The alternate size form, mean absolute third difference divided by mean absolute change, also cleared the same gates. Its Spearman versus the accel size form was about 0.9787 / 0.9757, below 0.995, with inversion about 0.0629 / 0.0657. The handed family is the positive third-difference share.

## 成績
Cloud prescreen. This result is not the seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=120 e_is=−0.1035；Clear n_is=33 e_is=−0.4513；Both n_is=125 e_is=−0.0538。XAUUSD H1 Fail n_is=127 e_is=−0.0452；Clear n_is=32 e_is=−0.1091；Both n_is=136 e_is=−0.0567。 No cell has n_is≥50 and e_is>0. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVACJHTF_PRESCREEN_FAIL` |
| 最佳非過閘 | proxy ≈**0.0110%/日** `XAUUSD-TVACJHTF-H1-TvacjClear-L24-M2-R48-TS48` n_is=32 e_is=−0.1091 e_oos=+0.1047 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-snap-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_jerk_htf_2026_12_12/`  
cloud run log：`research/evidence/_tvacj_prescreen_run.log`  
Bar caches：`research/evidence/wave32_nonoil_2026_12_09/bars`, force_fetch=false, source `local_npz_cache_force_fetch_false`. Sealed books `EURUSD_M5_6c37ad6319af.npz` and `XAUUSD_M5_d9213a8896ae.npz`.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Snap was not opened.  
PRESCREEN_FAIL does not upgrade claimable.  
Cloud prescreen finished 2026-12-12 16:32 HKT. The local desk seal has not run.
