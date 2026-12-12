# tick-volume-abs-change-ninth-diff-htf — Track 1 TVAC9

整理時間：2026-12-12 17:07（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-ninth-diff-htf-3a4a`  
Open tip：records the seal SHA below  
Screen commit：`baaef6f250e4f79d38790211e13f81d9d1c053be`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1154 TVAC8：local seal PRESCREEN_FAIL 0／6；accepted head `616c40e7178586c0a2bfa3b8b2a3cf89e8c8febf`
- Seal SHA `2d12d094003eb752814869945cb3e37fde2a55c2`
- Merge-base of #1154 stayed `d7d13486ec78ce7d6eead8fb612ad86b41770051`
- This tip merge-base equals the #1154 head. Git base equals that head.
- GitHub stack：attached above #1154, position 32 of 32. Stack object number 1120.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Eighth-diff was not reopened. Seventh-diff, crackle, snap, jerk, accel, median-time, late-share, trough-lag, peak-lag, and dir-sign-run were not reopened.
- Dir-sign-run stays a held rename of sealed #1135 stay-run. Turn-density stays closed.
- Held tips stay held, including pop, #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- Pop stays held. Its positive sixth-difference share cleared the share gates, but its size form Spearman versus sealed crackle size is ≈0.995665 / 0.995668, at or above 0.995. No pop PR.
- Ninth-diff is the positive ninth-difference share of absolute tick-volume changes. It is not a rename or rescale of sealed #1154, sealed #1151, sealed #1150, sealed #1149, sealed #1148, sealed #1147, held pop share, held expand share, or sealed price jerk.
- The ninth size form Spearman versus sealed crackle size is ≈0.970482 / 0.969365, below 0.995. Versus sealed snap size ≈0.946418 / 0.946494. Versus sealed jerk size ≈0.909127 / 0.912403. Versus sealed accel size ≈0.841297 / 0.845187. Versus eighth size ≈0.998292 / 0.997959. Eighth size was never sealed. Versus seventh size ≈0.994187 / 0.993463. Seventh size was never sealed. The written size-form hold is versus a sealed size form. The size-form hold versus a sealed size form did not fire. The handed family is the positive ninth-difference share.

## 機制
- Live series：sign(window close displacement) × share of look-window absolute tick-volume changes whose ninth difference is positive.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Ninth-diff is the share of those absolute changes where the change in the eighth difference is positive.
- Sealed #1154 is the positive eighth-difference share of the same absolute changes. Sealed #1151 is the positive seventh-difference share. Sealed #1150 is the positive fifth-difference share. Sealed #1149 is the positive fourth-difference share. Sealed #1148 is the positive third-difference share. Sealed #1147 is the positive second-difference share. Sealed price jerk is the acceleration of log returns. Held pop is the positive sixth-difference share.
- Level is the rolling mean of that share. Floor 0.50.
- `compute_tvac9_z_level` takes that share and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0. Geometry assert GEOM_OK.
- Modes：Tvac9Fail／Tvac9Clear／Tvac9Both

## Rolling level
Local recheck on the sealed wave32 books. H1 resample min_children=4. The hold did not fire.
- EURUSD H1：n=8297, median ≈0.5000, std ≈0.0339, IQR ≈0.0446, near-median share ≈0.271. Not nearly constant.
- XAUUSD H1：n=8294, median ≈0.4940, std ≈0.0349, IQR ≈0.0476, near-median share ≈0.239. Not nearly constant.
- Cloud probe n was 8295 and 8285. Local n matches the runner H1 resample.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.

## Neighbor hold
Local H1 unsigned level Spearman / sampled pair inversion, seed 1155. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01. Standing inverse is |Spearman| ≥0.995.
- Versus sealed #1154 ≈0.0248 / 0.4869 and ≈−0.0156 / 0.4988. Cloud was ≈0.0278 / 0.4909 and ≈−0.0160 / 0.5064.
- Versus sealed #1151 ≈−0.5950 / 0.7333 and ≈−0.6501 / 0.7479. Cloud was ≈−0.5924 / 0.7313 and ≈−0.6479 / 0.7514.
- Versus sealed #1150 ≈0.2785 / 0.3993 and ≈0.3528 / 0.3773. Cloud was ≈0.2745 / 0.4020 and ≈0.3529 / 0.3741.
- Versus held pop share ≈−0.0772 / 0.5267 and ≈0.0098 / 0.5027. Cloud was ≈−0.0813 / 0.5280 and ≈0.0051 / 0.4980.
- Versus sealed #1149 ≈0.0640 / 0.4801 and ≈−0.0388 / 0.5150. Cloud was ≈0.0705 / 0.4767 and ≈−0.0364 / 0.5125.
- Versus sealed #1148 ≈−0.1486 / 0.5522 and ≈−0.1165 / 0.5399. Cloud was ≈−0.1509 / 0.5522 and ≈−0.1165 / 0.5403.
- Versus sealed #1147 ≈0.0055 / 0.5025 and ≈0.1275 / 0.4529. Cloud was ≈0.0034 / 0.4987 and ≈0.1283 / 0.4559.
- Versus sealed #1146 ≈0.0057 / 0.4943 and ≈−0.0008 / 0.5018. Cloud was ≈0.0056 / 0.4978 and ≈0.0029 / 0.4992.
- Versus sealed #1144 ≈0.0106 / 0.4921 and ≈0.0041 / 0.5010. Cloud was ≈0.0105 / 0.4961 and ≈0.0081 / 0.4976.
- Versus held expand share ≈0.0907 / 0.4655 and ≈−0.0174 / 0.5095. Cloud was ≈0.0934 / 0.4679 and ≈−0.0233 / 0.5079.
- Versus sealed price jerk ≈−0.1042 / 0.5347 and ≈0.0284 / 0.4963. Cloud was ≈−0.1055 / 0.5360 and ≈0.0294 / 0.4902.
- Complements of #1154, #1151, #1150, held pop share, #1149, #1148, #1147, #1146, #1144, and held expand share also stayed inside the same gates.
- Every named Spearman stays below 0.995 and above −0.995. Every pair inversion stays above 0.01 and below 0.99. The inverse and complement gates do not fire. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- The alternate size form, mean absolute ninth difference divided by mean absolute change, also stayed inside the same gates versus every sealed size form. Local Spearman versus sealed crackle size was ≈0.970482 / 0.969365, below 0.995, inversion ≈0.075500 / 0.075450. Cloud was ≈0.970329 / 0.969475. Versus snap size ≈0.946418 / 0.946494. Versus jerk size ≈0.909127 / 0.912403. Versus accel size ≈0.841297 / 0.845187. Versus held pop size ≈0.985158 / 0.984012. Pop size was never sealed. Versus eighth size ≈0.998292 / 0.997959. Eighth size was never sealed. Versus seventh size ≈0.994187 / 0.993463. Seventh size was never sealed. The handed family is the positive ninth-difference share.

## 成績
Local rerun. Cloud PRESCREEN_FAIL is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=100 e_is=−0.1591；Clear n_is=24 e_is=−0.4524；Both n_is=103 e_is=−0.1474。XAUUSD H1 Fail n_is=76 e_is=−0.2073；Clear n_is=11 e_is=−0.7065；Both n_is=77 e_is=−0.2082。 No cell has n_is≥50 and e_is>0. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVAC9HTF_PRESCREEN_FAIL` |
| 最佳非過閘 | proxy ≈**0.0538%/日** `EURUSD-TVAC9HTF-H1-Tvac9Both-L24-M2-R48-TS48` n_is=103 e_is=−0.1474 e_oos=+0.1690 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-tenth-diff-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_ninth_diff_htf_2026_12_12/`  
local run log：`research/evidence/_tvac9_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false, source `local_npz_cache_force_fetch_false`. Sealed books `EURUSD_M5_6c37ad6319af.npz` and `XAUUSD_M5_d9213a8896ae.npz`. Runner evidence rows point at that sealed cache through the local junction, sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12` and `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, pop, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Tenth-diff was not opened.  
PRESCREEN_FAIL does not upgrade claimable.  
Local seal finished 2026-12-12 17:07 HKT.
Seal commit：`103101a19c14b41a25707246718d482701e2d893`. The following commit records this SHA. The seal commit is not moved.
