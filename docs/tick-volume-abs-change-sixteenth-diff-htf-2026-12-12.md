# tick-volume-abs-change-sixteenth-diff-htf — Track 1 TVAC16

整理時間：2026-12-12 18:12（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-sixteenth-diff-htf-3a4a`  
Local seal：PRESCREEN_FAIL 0／6. Full 24 was not opened.  
Screen commit：`d4aa3245b80aa957ff933b4188dd417f2c0f2bd4`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1165 TVAC15：local seal ZERO_FAMILY_EXHAUSTED 0／24 after local prescreen 2／6；accepted head `a6da19977cf855ce3a154b3aa2676a9967104cef`
- Seal SHA `c69fec19d8cdf010575db392f4733f580511a08b`
- Merge-base of #1165 stayed `30811ef9b273064fc03037fd94b478155f4bd80a`
- This tip merge-base equals the #1165 head. Git base equals that head.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Fifteenth-diff was not reopened. Fourteenth-diff, thirteenth-diff, twelfth-diff, eleventh-diff, tenth-diff, ninth-diff, eighth-diff, seventh-diff, crackle, snap, jerk, accel, median-time, late-share, trough-lag, peak-lag, and dir-sign-run were not reopened.
- Dir-sign-run stays a held rename of sealed #1135 stay-run. Turn-density stays closed.
- Held tips stay held, including pop, #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- Pop stays held. Its positive sixth-difference share cleared the share gates, but its size form Spearman versus sealed crackle size is ≈0.995665 / 0.995668, at or above 0.995. No pop PR.
- Sixteenth-diff is the positive sixteenth-difference share of absolute tick-volume changes. It is not a rename or rescale of sealed #1165, sealed #1164, sealed #1163, sealed #1161, sealed #1159, sealed #1157, sealed #1155, sealed #1154, sealed #1151, sealed #1150, sealed #1149, sealed #1148, sealed #1147, held pop share, held expand share, or sealed price jerk.
- The written size-form hold is versus a sealed size form. The size-form hold versus a sealed size form did not fire. The handed family is the positive sixteenth-difference share.

## 機制
- Live series：sign(window close displacement) × share of look-window absolute tick-volume changes whose sixteenth difference is positive.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Sixteenth-diff is the share of those absolute changes where the change in the fifteenth difference is positive.
- Sealed #1165 is the positive fifteenth-difference share of the same absolute changes. Sealed #1164 is the positive fourteenth-difference share. Sealed #1163 is the positive thirteenth-difference share. Sealed #1161 is the positive twelfth-difference share. Sealed #1159 is the positive eleventh-difference share. Sealed #1157 is the positive tenth-difference share. Sealed #1155 is the positive ninth-difference share. Sealed #1154 is the positive eighth-difference share. Sealed #1151 is the positive seventh-difference share. Sealed #1150 is the positive fifth-difference share. Sealed #1149 is the positive fourth-difference share. Sealed #1148 is the positive third-difference share. Sealed #1147 is the positive second-difference share. Sealed price jerk is the acceleration of log returns. Held pop is the positive sixth-difference share.
- Level is the rolling mean of that share. Floor 0.50.
- `compute_tvac16_z_level` takes that share and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the binomial probe series, maxdiff 0 on EURUSD and on XAUUSD. The same level matches the iterated sixteenth difference, maxdiff 0. Geometry assert GEOM_OK.
- The screened series uses the binomial expansion of the sixteenth difference. Compute requires len(vals) >= 18.
- Modes：Tvac16Fail／Tvac16Clear／Tvac16Both
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Local recheck on the sealed wave32 books. H1 resample min_children=4. The hold did not fire.
- EURUSD H1：n=8297, median 0.5000, std ≈0.0286, IQR ≈0.0357, near-median share ≈0.318. Not nearly constant.
- XAUUSD H1：n=8294, median ≈0.4940, std ≈0.0333, IQR ≈0.0417, near-median share ≈0.200. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.
- Cloud probe n was 8295 and 8285. Local n is the seal figure.

## Neighbor hold
Local H1 unsigned level Spearman / sampled pair inversion, seed 1167. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01. Standing inverse is |Spearman| ≥0.995. Higher-diff sealed levels matched the iterated-difference series, maxdiff 0.
- Versus sealed #1165 ≈−0.0656 / 0.5228 and ≈−0.0093 / 0.4998.
- Versus sealed #1164 ≈−0.7183 / 0.8172 and ≈−0.7285 / 0.8063.
- Versus sealed #1163 ≈0.0381 / 0.4903 and ≈0.0142 / 0.4979.
- Versus sealed #1161 ≈0.4179 / 0.3269 and ≈0.5224 / 0.2977.
- Versus sealed #1159 ≈−0.0228 / 0.5052 and ≈−0.0061 / 0.4969.
- Versus sealed #1157 ≈−0.2400 / 0.5943 and ≈−0.3590 / 0.6340.
- Versus sealed #1155 ≈0.0236 / 0.4928 and ≈0.0386 / 0.4871.
- Versus sealed #1154 ≈0.0634 / 0.4810 and ≈0.2628 / 0.4006.
- Versus sealed #1151 ≈−0.0294 / 0.5121 and ≈−0.0608 / 0.5164.
- Versus held pop share ≈0.0296 / 0.4850 and ≈−0.2091 / 0.5781.
- Versus sealed #1150 ≈0.0120 / 0.4944 and ≈0.0657 / 0.4729.
- Versus sealed #1149 ≈−0.0251 / 0.5126 and ≈0.0746 / 0.4733.
- Versus sealed #1148 ≈0.0046 / 0.5034 and ≈−0.0604 / 0.5215.
- Versus sealed #1147 ≈0.0262 / 0.4937 and ≈−0.0055 / 0.5047.
- Versus sealed #1146 ≈0.0857 / 0.4763 and ≈0.0572 / 0.4802.
- Versus sealed #1144 ≈0.0828 / 0.4753 and ≈0.0502 / 0.4814.
- Versus held expand share ≈0.0194 / 0.4882 and ≈0.1313 / 0.4524.
- Versus sealed price jerk ≈−0.0830 / 0.5352 and ≈0.0623 / 0.4826.
- Complements of those named series also stayed inside the same gates.
- Spearman stayed below 0.995 and above −0.995. Pair inversion stayed above 0.01 and below 0.99. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- Size form recomputed locally: mean absolute sixteenth difference divided by mean absolute change, then the rolling mean. Spearman versus every sealed size form stayed below 0.995. Versus sealed accel size ≈0.744842 / 0.725365. Versus sealed jerk size ≈0.818644 / 0.797920. Versus sealed snap size ≈0.862122 / 0.840247. Versus sealed crackle size ≈0.896616 / 0.874743. Versus held pop size ≈0.921026 / 0.901996. Pop size was never sealed. Versus seventh size ≈0.940655 / 0.924159. Seventh size was never sealed. Versus eighth size ≈0.956027 / 0.942702. Eighth size was never sealed. Versus ninth size ≈0.967913 / 0.957867. Ninth size was never sealed. Versus tenth size ≈0.977581 / 0.970357. Tenth size was never sealed. Versus eleventh size ≈0.984932 / 0.980116. Eleventh size was never sealed. Versus twelfth size ≈0.990786 / 0.987985. Twelfth size was never sealed. Versus thirteenth size ≈0.994903 / 0.993367. Thirteenth size was never sealed. Versus fourteenth size ≈0.997885 / 0.997269. Fourteenth size was never sealed. Versus fifteenth size ≈0.999348 / 0.999127. Fifteenth size was never sealed. SIZE_FORM_SEALED_HITS was empty. The handed family is the positive sixteenth-difference share.

## 成績
Local rerun. Cloud PRESCREEN_FAIL is not this seal. Local gate figures match the cloud screen. Cloud is still not the seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=108 e_is=−0.1831；Clear n_is=17 e_is=−0.4541；Both n_is=109 e_is=−0.1645。XAUUSD H1 Fail n_is=86 e_is=−0.2176；Clear n_is=15 e_is=+0.0498；Both n_is=88 e_is=−0.1894。 No cell has n_is≥50 and e_is>0, so the full 24 stayed closed. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVAC16HTF_PRESCREEN_FAIL` |
| 最佳非過閘 | proxy ≈**0.0158%/日** `XAUUSD-TVAC16HTF-H1-Tvac16Clear-L24-M2-R48-TS48` n_is=15 e_is=+0.0498 e_oos=+0.4505 proxy 0.00015802827155296308 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-seventeenth-diff-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_sixteenth_diff_htf_2026_12_12/`  
local run log：`research/evidence/_tvac16_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false, source `local_npz_cache_force_fetch_false`. Sealed books `EURUSD_M5_6c37ad6319af.npz` and `XAUUSD_M5_d9213a8896ae.npz`. Runner evidence rows point at that sealed cache through the local junction, sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12` and `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, pop, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Seventeenth-diff was not opened.  
PRESCREEN_FAIL does not upgrade claimable.  
Local seal finished 2026-12-12 18:12 HKT.  
Seal commit：`79e36ec5671e8ce24c79af74d98aaeb0ee773486`. The following commit records this SHA. The seal commit is not moved.
