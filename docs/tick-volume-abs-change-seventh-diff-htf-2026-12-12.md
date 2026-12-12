# tick-volume-abs-change-seventh-diff-htf — Track 1 TVAC7

整理時間：2026-12-12 16:52（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-seventh-diff-htf-3a4a`  
Open tip：records the seal SHA below  
Screen commit：`aca21a1ea04f592499946eaa265138b6b384781d`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1150 TVACCK：local seal ZERO_FAMILY_EXHAUSTED 0／24；accepted head `765aefaebdcd0e97b252797110608fe96fb48ef0`
- Seal SHA `4e07e19e3a3c8f4b1631cf899a4a142cba8c31c5`
- Merge-base of #1150 stayed `a9a8a492c2c0df1b243d6e677a5ff630fcafa26e`
- This tip merge-base equals the #1150 head. Git base equals that head.
- GitHub stack：attached above #1150, position 30 of 30. Stack object number 1120.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Crackle was not reopened. Snap, jerk, accel, median-time, late-share, trough-lag, peak-lag, and dir-sign-run were not reopened.
- Dir-sign-run stays a held rename of sealed #1135 stay-run. Turn-density stays closed.
- Held tips stay held, including #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- The crackle runner names tick-volume-abs-change-pop as the next family. Pop is held. Its positive sixth-difference share cleared the share gates, but its size form Spearman versus sealed crackle size is ≈0.995665 / 0.995668, at or above 0.995. No pop PR. No pop screen.
- Seventh-diff is the positive seventh-difference share of absolute tick-volume changes. It is not a rename or rescale of sealed #1150, sealed #1149, sealed #1148, sealed #1147, held pop share, held expand share, or sealed price jerk.
- The seventh size form Spearman versus sealed crackle size is ≈0.989741 / 0.990138, below 0.995. Versus sealed snap size ≈0.972920 / 0.974203. Versus sealed jerk size ≈0.942525 / 0.947666. The size-form hold versus a sealed size form did not fire. The handed family is the positive seventh-difference share.

## 機制
- Live series：sign(window close displacement) × share of look-window absolute tick-volume changes whose seventh difference is positive.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Seventh-diff is the share of those absolute changes where the change in the sixth difference is positive.
- Sealed #1150 is the positive fifth-difference share of the same absolute changes. Sealed #1149 is the positive fourth-difference share. Sealed #1148 is the positive third-difference share. Sealed #1147 is the positive second-difference share. Sealed price jerk is the acceleration of log returns. Held pop is the positive sixth-difference share.
- Level is the rolling mean of that share. Floor 0.50.
- `compute_tvac7_z_level` takes that share and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0.
- Modes：Tvac7Fail／Tvac7Clear／Tvac7Both

## Rolling level
Local recheck on the sealed wave32 books. H1 resample min_children=4. The hold did not fire.
- EURUSD H1：n=8297, median ≈0.5000, std ≈0.0353, IQR ≈0.0469, near-median share ≈0.242. Not nearly constant.
- XAUUSD H1：n=8294, median ≈0.5052, std ≈0.0375, IQR ≈0.0495, near-median share ≈0.197. Not nearly constant.
- Cloud probe n was 8295 and 8285. Local n matches the runner H1 resample.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.

## Neighbor hold
Local H1 unsigned level Spearman / sampled pair inversion, seed 1151. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01. Standing inverse is |Spearman| ≥0.995.
- Versus sealed #1150 ≈−0.5488 / 0.7073 and ≈−0.5614 / 0.7098. Cloud was ≈−0.5493 / 0.7059 and ≈−0.5684 / 0.7134.
- Versus held pop share ≈0.0946 / 0.4589 and ≈0.0251 / 0.4943. Cloud was ≈0.0977 / 0.4652 and ≈0.0279 / 0.4906.
- Versus sealed #1149 ≈−0.1142 / 0.5424 and ≈0.0221 / 0.4915. Cloud was ≈−0.1186 / 0.5400 and ≈0.0258 / 0.4913.
- Versus sealed #1148 ≈0.2506 / 0.4094 and ≈0.2233 / 0.4198. Cloud was ≈0.2546 / 0.4101 and ≈0.2277 / 0.4200.
- Versus sealed #1147 ≈0.0311 / 0.4875 and ≈−0.1428 / 0.5462. Cloud was ≈0.0331 / 0.4890 and ≈−0.1429 / 0.5487.
- Versus sealed #1146 ≈−0.1005 / 0.5351 and ≈−0.0463 / 0.5195. Cloud was ≈−0.1040 / 0.5358 and ≈−0.0450 / 0.5160.
- Versus sealed #1144 ≈−0.1003 / 0.5363 and ≈−0.0599 / 0.5210. Cloud was ≈−0.1035 / 0.5355 and ≈−0.0577 / 0.5200.
- Versus held expand share ≈−0.0764 / 0.5300 and ≈−0.1133 / 0.5387. Cloud was ≈−0.0769 / 0.5258 and ≈−0.1159 / 0.5400.
- Versus sealed price jerk ≈0.0922 / 0.4653 and ≈−0.0514 / 0.5198. Cloud was ≈0.0879 / 0.4696 and ≈−0.0577 / 0.5195.
- Complements of #1150, held pop share, #1149, #1148, #1147, #1146, #1144, and held expand share also stayed inside the same gates.
- Every named Spearman stays below 0.995 and above −0.995. Every pair inversion stays above 0.01 and below 0.99. The inverse and complement gates do not fire. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- The alternate size form, mean absolute seventh difference divided by mean absolute change, also stayed inside the same gates versus sealed size forms. Local Spearman versus sealed crackle size was ≈0.989741 / 0.990138, below 0.995, inversion ≈0.043000 / 0.042150. Cloud was ≈0.989676 / 0.990191. Versus snap size ≈0.972920 / 0.974203. Versus jerk size ≈0.942525 / 0.947666. Versus held pop size ≈0.996947 / 0.996891. Pop size was never sealed. The handed family is the positive seventh-difference share.

## 成績
Local rerun. Cloud PRESCREEN_FAIL is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=105 e_is=−0.2747；Clear n_is=18 e_is=−0.5214；Both n_is=107 e_is=−0.2913。XAUUSD H1 Fail n_is=105 e_is=−0.0945；Clear n_is=19 e_is=+0.1467；Both n_is=105 e_is=−0.0555。 No cell has n_is≥50 and e_is>0. XAUUSD Clear e_is>0 but n_is=19, below the escalate gate. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVAC7HTF_PRESCREEN_FAIL` |
| 最佳非過閘 | proxy ≈**0.0715%/日** `XAUUSD-TVAC7HTF-H1-Tvac7Both-L24-M2-R48-TS48` n_is=105 e_is=−0.0555 e_oos=+0.2222 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-eighth-diff-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_seventh_diff_htf_2026_12_12/`  
local run log：`research/evidence/_tvac7_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false, source `local_npz_cache_force_fetch_false`. Sealed books `EURUSD_M5_6c37ad6319af.npz` and `XAUUSD_M5_d9213a8896ae.npz`. Runner evidence rows point at that sealed cache through the local junction, sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12` and `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, pop, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Eighth-diff was not opened.  
PRESCREEN_FAIL does not upgrade claimable.  
Local seal finished 2026-12-12 16:52 HKT.
Seal commit：`5fd6baf8233503c24798d2e0c5e704b82d66809b`. The following commit records this SHA. The seal commit is not moved.
