# tick-volume-abs-change-snap-htf — Track 1 TVACSN

整理時間：2026-12-12 16:38（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-snap-htf-3a4a`  
Open tip：records the seal SHA below  
Screen commit：`d836244c92a4498f9f92d071db7775c564207047`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1148 TVACJ：local seal PRESCREEN_FAIL 0／6；accepted head `0fecbcad5908dc15ba48fcc16de6b4ac783ee7f3`
- Seal SHA `6ad615341a823c274933a6c383c5e25208277a8c`
- Merge-base of #1148 stayed `ef822bbcb8f76a427dd9d2b12c3212a856b3cfc4`
- This tip merge-base equals the #1148 head. Git base equals that head.
- GitHub stack：attached above #1148, position 28 of 28. Stack object number 1120.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Jerk was not reopened. Accel, median-time, late-share, trough-lag, peak-lag, and dir-sign-run were not reopened.
- Dir-sign-run stays a held rename of sealed #1135 stay-run. Turn-density stays closed.
- Held tips stay held, including #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- The jerk runner names tick-volume-abs-change-snap as the next family.
- Snap is the positive fourth-difference share of absolute tick-volume changes. It is not a rename or rescale of sealed #1148, sealed #1147, sealed #1146, sealed #1144, held expand share, or sealed price jerk.

## 機制
- Live series：sign(window close displacement) × share of look-window absolute tick-volume changes whose fourth difference is positive.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Snap is the share of those absolute changes where the change in the third difference is positive.
- Sealed #1148 is the positive third-difference share of the same absolute changes. Sealed #1147 is the positive second-difference share. Sealed price jerk is the acceleration of log returns.
- Level is the rolling mean of that share. Floor 0.49.
- `compute_tvacsn_z_level` takes that share and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0.
- Modes：TvacsnFail／TvacsnClear／TvacsnBoth

## Rolling level
Local recheck on the sealed wave32 books. H1 resample min_children=4. The hold did not fire.
- EURUSD H1：n=8297, median ≈0.4890, std ≈0.0394, IQR ≈0.0548, near-median share ≈0.200. Not nearly constant.
- XAUUSD H1：n=8294, median ≈0.4912, std ≈0.0400, IQR ≈0.0570, near-median share ≈0.193. Not nearly constant.
- Cloud probe n was 8295 and 8285. Local n matches the runner H1 resample.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.

## Neighbor hold
Local H1 unsigned level Spearman / sampled pair inversion, seed 1149. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01. Standing inverse is |Spearman| ≥0.995.
- Versus sealed #1148 ≈0.0337 / 0.4905 and ≈0.0236 / 0.4899. Cloud was ≈0.0371 / 0.4876 and ≈0.0286 / 0.4907.
- Versus sealed #1147 ≈−0.2970 / 0.6061 and ≈−0.3399 / 0.6134. Cloud was ≈−0.2985 / 0.6036 and ≈−0.3360 / 0.6169.
- Versus sealed #1146 ≈0.0434 / 0.4859 and ≈0.0321 / 0.4900. Cloud was ≈0.0399 / 0.4863 and ≈0.0314 / 0.4896.
- Versus sealed #1144 ≈0.0448 / 0.4836 and ≈0.0413 / 0.4901. Cloud was ≈0.0407 / 0.4862 and ≈0.0405 / 0.4866.
- Versus held expand share ≈−0.0286 / 0.5118 and ≈0.0817 / 0.4751. Cloud was ≈−0.0272 / 0.5098 and ≈0.0644 / 0.4784.
- Versus sealed price jerk ≈0.0577 / 0.4766 and ≈0.0207 / 0.4985. Cloud was ≈0.0503 / 0.4832 and ≈0.0232 / 0.4923.
- Complements of #1148, #1147, #1146, #1144, and held expand share also stayed inside the same gates.
- Every named Spearman stays below 0.995 and above −0.995. Every pair inversion stays above 0.01 and below 0.99. The inverse and complement gates do not fire. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.

## 成績
Local rerun. Cloud PRESCREEN_FAIL is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=109 e_is=−0.0919；Clear n_is=27 e_is=−0.4933；Both n_is=112 e_is=−0.1257。XAUUSD H1 Fail n_is=102 e_is=−0.2979；Clear n_is=30 e_is=−0.2855；Both n_is=108 e_is=−0.2557。 No cell has n_is≥50 and e_is>0. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVACSNHTF_PRESCREEN_FAIL` |
| 最佳非過閘 | proxy ≈**0.0080%/日** `XAUUSD-TVACSNHTF-H1-TvacsnFail-L24-M2-R48-TS48` n_is=102 e_is=−0.2979 e_oos=+0.0249 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-crackle-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_snap_htf_2026_12_12/`  
local run log：`research/evidence/_tvacsn_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false, source `local_npz_cache_force_fetch_false`. Sealed books `EURUSD_M5_6c37ad6319af.npz` and `XAUUSD_M5_d9213a8896ae.npz`. Runner evidence rows point at that sealed cache through the local junction, sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12` and `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Crackle was not opened.  
PRESCREEN_FAIL does not upgrade claimable.  
Local seal finished 2026-12-12 16:38 HKT.
Seal commit：`5ce311747dee181a7ecaa29f49e448161ebd155b`. The following commit records this SHA. The seal commit is not moved.
