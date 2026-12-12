# tick-volume-abs-change-crackle-htf — Track 1 TVACCK

整理時間：2026-12-12 16:45（香港時間 UTC+8）  
Worker：cloud prescreen · Exness M5  
Branch：`cursor/tick-volume-abs-change-crackle-htf-3a4a`  
Open tip：handed for the local desk seal  
Screen commit：`50a8879065ce97d5ecc91089274d1a3669fa983f`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud ZERO_FAMILY_EXHAUSTED is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1149 TVACSN：local seal PRESCREEN_FAIL 0／6；accepted head `a9a8a492c2c0df1b243d6e677a5ff630fcafa26e`
- Seal SHA `5ce311747dee181a7ecaa29f49e448161ebd155b`
- Merge-base of #1149 stayed `0fecbcad5908dc15ba48fcc16de6b4ac783ee7f3`
- This tip merge-base equals the #1149 head. Git base equals that head.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Snap was not reopened. Jerk, accel, median-time, late-share, trough-lag, peak-lag, and dir-sign-run were not reopened.
- Dir-sign-run stays a held rename of sealed #1135 stay-run. Turn-density stays closed.
- Held tips stay held, including #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- The snap runner names tick-volume-abs-change-crackle as the next family.
- Crackle is the positive fifth-difference share of absolute tick-volume changes. It is not a rename or rescale of sealed #1149, sealed #1148, sealed #1147, held expand share, or sealed price jerk.

## 機制
- Live series：sign(window close displacement) × share of look-window absolute tick-volume changes whose fifth difference is positive.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Crackle is the share of those absolute changes where the change in the fourth difference is positive.
- Sealed #1149 is the positive fourth-difference share of the same absolute changes. Sealed #1148 is the positive third-difference share. Sealed #1147 is the positive second-difference share. Sealed price jerk is the acceleration of log returns.
- Level is the rolling mean of that share. Floor 0.50.
- `compute_tvacck_z_level` takes that share and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0.
- Modes：TvacckFail／TvacckClear／TvacckBoth

## Rolling level
Cloud recheck on the sealed wave32 books. H1 resample. The hold did not fire.
- EURUSD H1：n=8295, median ≈0.5000, std ≈0.0385, IQR ≈0.0532, near-median share ≈0.210. Not nearly constant.
- XAUUSD H1：n=8285, median ≈0.4954, std ≈0.0379, IQR ≈0.0509, near-median share ≈0.221. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.

## Neighbor hold
Cloud H1 unsigned level Spearman / sampled pair inversion. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01.
- Versus sealed #1149 ≈0.0006 / 0.4997 and ≈−0.0016 / 0.5008.
- Versus sealed #1148 ≈−0.5138 / 0.6835 and ≈−0.5458 / 0.6989.
- Versus sealed #1147 ≈0.0219 / 0.4925 and ≈0.1117 / 0.4619.
- Versus sealed #1146 ≈0.0678 / 0.4768 and ≈−0.0130 / 0.5044.
- Versus sealed #1144 ≈0.0733 / 0.4752 and ≈−0.0036 / 0.5013.
- Versus held expand share ≈0.1234 / 0.4581 and ≈0.2816 / 0.4012.
- Versus sealed price jerk ≈−0.0501 / 0.5181 and ≈−0.0097 / 0.5030.
- Every named Spearman stays below 0.995 and above −0.995. Every pair inversion stays above 0.01 and below 0.99. The inverse and complement gates do not fire. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- The alternate size form, mean absolute fifth difference divided by mean absolute change, also cleared the same gates. Its Spearman versus the snap size form was about 0.9940 / 0.9940, below 0.995, with inversion about 0.0330 / 0.0329. Versus jerk size it was about 0.9777 / 0.9808. The handed family is the positive fifth-difference share.

## 成績
Cloud screen. This result is not the seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=108 e_is=+0.1153；Clear n_is=30 e_is=−0.6600；Both n_is=112 e_is=+0.0162。XAUUSD H1 Fail n_is=99 e_is=−0.0427；Clear n_is=26 e_is=+0.1530；Both n_is=105 e_is=−0.1234。 EURUSD Fail and EURUSD Both have n_is≥50 and e_is>0. |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_TVACCKHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘 | proxy ≈**0.0500%/日** `GBPUSD-TVACCKHTF-H1-TvacckFail-L24-M2-R48-TS48` n_is=100 e_is=−0.2749 e_oos=+0.1362 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-pop-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_crackle_htf_2026_12_12/`  
cloud run log：`research/evidence/_tvacck_prescreen_run.log`  
Bar caches：`research/evidence/wave32_nonoil_2026_12_09/bars`, force_fetch=false, source `local_npz_cache_force_fetch_false`. Sealed books `EURUSD_M5_6c37ad6319af.npz` and `XAUUSD_M5_d9213a8896ae.npz`.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Pop was not opened.  
ZERO_FAMILY_EXHAUSTED does not upgrade claimable.  
Cloud screen finished 2026-12-12 16:45 HKT. The local desk seal has not run.
Screen commit：`50a8879065ce97d5ecc91089274d1a3669fa983f`. The following commit records this SHA. The screen commit is not moved.
