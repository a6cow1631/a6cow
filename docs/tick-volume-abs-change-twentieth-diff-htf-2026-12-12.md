# tick-volume-abs-change-twentieth-diff-htf — Track 1 TVAC20

整理時間：2026-12-12 18:53（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-twentieth-diff-htf-3a4a`  
Local seal：PRESCREEN_FAIL 0／6. Full 24 was not opened.  
Screen commit：`e89b92a9f4f409671803512ef296f9a495f99531`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1172 TVAC19：local seal PRESCREEN_FAIL 0／6；full 24 stayed closed；accepted head `cd318369ad56609ef23c4a5d334ef6f183038a62`
- Seal SHA `b257a0075c0f0cb284be056e8cc56badb5178962`
- Merge-base of #1172 stayed `944a4a8094ab95a906acf03e6fa985fe3b75e38c`
- This tip merge-base equals the #1172 head. Git base equals that head.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Nineteenth-diff was not reopened. Eighteenth-diff, seventeenth-diff, sixteenth-diff, fifteenth-diff, fourteenth-diff, thirteenth-diff, twelfth-diff, eleventh-diff, tenth-diff, ninth-diff, eighth-diff, seventh-diff, crackle, snap, jerk, accel, median-time, late-share, trough-lag, peak-lag, and dir-sign-run were not reopened.
- Dir-sign-run stays a held rename of sealed #1135 stay-run. Turn-density stays closed.
- Held tips stay held, including pop, #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- Pop stays held. Its positive sixth-difference share cleared the share gates, but its size form Spearman versus sealed crackle size is ≈0.995665 / 0.995668, at or above 0.995. No pop PR.
- Twentieth-diff is the positive twentieth-difference share of absolute tick-volume changes. It is not a rename or rescale of sealed #1172, sealed #1170, sealed #1168, sealed #1167, sealed #1165, sealed #1164, sealed #1163, sealed #1161, sealed #1159, sealed #1157, sealed #1155, sealed #1154, sealed #1151, sealed #1150, sealed #1149, sealed #1148, sealed #1147, held pop share, held expand share, or sealed price jerk.
- The written size-form hold is versus a sealed size form. The size-form hold versus a sealed size form did not fire. The handed family is the positive twentieth-difference share.

## 機制
- Live series：sign(window close displacement) × share of look-window absolute tick-volume changes whose twentieth difference is positive.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Twentieth-diff is the share of those absolute changes where the change in the nineteenth difference is positive.
- Sealed #1172 is the positive nineteenth-difference share of the same absolute changes. Sealed #1170 is the positive eighteenth-difference share. Sealed #1168 is the positive seventeenth-difference share. Sealed #1167 is the positive sixteenth-difference share. Sealed #1165 is the positive fifteenth-difference share. Sealed #1164 is the positive fourteenth-difference share. Sealed #1163 is the positive thirteenth-difference share. Sealed #1161 is the positive twelfth-difference share. Sealed #1159 is the positive eleventh-difference share. Sealed #1157 is the positive tenth-difference share. Sealed #1155 is the positive ninth-difference share. Sealed #1154 is the positive eighth-difference share. Sealed #1151 is the positive seventh-difference share. Sealed #1150 is the positive fifth-difference share. Sealed #1149 is the positive fourth-difference share. Sealed #1148 is the positive third-difference share. Sealed #1147 is the positive second-difference share. Sealed price jerk is the acceleration of log returns. Held pop is the positive sixth-difference share.
- Level is the rolling mean of that share. Floor 0.50.
- `compute_tvac20_z_level` takes that share and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the binomial probe series, maxdiff 0 on EURUSD and on XAUUSD. The same level matches the iterated twentieth difference, maxdiff 0. Geometry assert GEOM_OK.
- The screened series uses the binomial expansion of the twentieth difference. Compute requires len(vals) >= 22.
- H1 look=24 has 23 absolute changes, so the twentieth difference is finite on the prescreen books. H4 look=12 has 11 absolute changes, so the twentieth difference is not finite under the locked H4 look. The local screen did not escalate.
- Modes：Tvac20Fail／Tvac20Clear／Tvac20Both
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Local recheck on the sealed wave32 books. H1 resample min_children=4. The hold did not fire.
- EURUSD H1：n=8297, median 0.5000, std ≈0.0295, IQR ≈0.0278, near-median share ≈0.311. Not nearly constant.
- XAUUSD H1：n=8294, median 0.5000, std ≈0.0321, IQR ≈0.0417, near-median share ≈0.181. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.
- Cloud probe n was 8295 and 8285. Local n is the seal figure.

## Neighbor hold
Local H1 unsigned level Spearman / sampled pair inversion, seed 1174. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01. Standing inverse is |Spearman| ≥0.995. Higher-diff sealed levels matched the iterated-difference series, maxdiff 0.
- Versus sealed #1172 ≈0.0168 / 0.4988 and ≈−0.0343 / 0.5143.
- Versus sealed #1170 ≈−0.8056 / 0.8806 and ≈−0.7320 / 0.8224.
- Versus sealed #1168 ≈0.0657 / 0.4642 and ≈0.0269 / 0.4876.
- Versus sealed #1167 ≈0.6271 / 0.2216 and ≈0.5252 / 0.2748.
- Versus sealed #1165 ≈−0.0187 / 0.5122 and ≈−0.0583 / 0.5237.
- Versus sealed #1164 ≈−0.4323 / 0.6819 and ≈−0.3378 / 0.6400.
- Versus sealed #1163 ≈−0.0110 / 0.4984 and ≈0.0457 / 0.4821.
- Versus sealed #1161 ≈0.2835 / 0.3869 and ≈0.2194 / 0.4133.
- Versus sealed #1159 ≈−0.0304 / 0.5193 and ≈−0.0332 / 0.5126.
- Versus sealed #1157 ≈−0.1746 / 0.5740 and ≈−0.1437 / 0.5537.
- Versus sealed #1155 ≈−0.0203 / 0.5038 and ≈0.0353 / 0.4820.
- Versus sealed #1154 ≈0.1596 / 0.4348 and ≈0.0850 / 0.4670.
- Versus sealed #1151 ≈−0.0224 / 0.5126 and ≈−0.1118 / 0.5436.
- Versus held pop share ≈−0.0048 / 0.5029 and ≈−0.0787 / 0.5355.
- Versus sealed #1150 ≈0.0194 / 0.4899 and ≈0.0309 / 0.4830.
- Versus sealed #1149 ≈−0.0051 / 0.5011 and ≈−0.0294 / 0.5072.
- Versus sealed #1148 ≈0.0308 / 0.4924 and ≈−0.0024 / 0.5043.
- Versus sealed #1147 ≈−0.0235 / 0.5136 and ≈−0.0598 / 0.5283.
- Versus sealed #1146 ≈0.0475 / 0.4749 and ≈0.0257 / 0.4918.
- Versus sealed #1144 ≈0.0469 / 0.4766 and ≈0.0194 / 0.4957.
- Versus held expand share ≈−0.0374 / 0.5143 and ≈0.0574 / 0.4788.
- Versus sealed price jerk ≈−0.1280 / 0.5469 and ≈0.0083 / 0.4991.
- Complements of those named series also stayed inside the same gates.
- Spearman stayed below 0.995 and above −0.995. Pair inversion stayed above 0.01 and below 0.99. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- Size form recomputed locally: mean absolute twentieth difference divided by mean absolute change, then the rolling mean. Spearman versus every sealed size form stayed below 0.995. Versus sealed accel size ≈0.708731 / 0.674901. Versus sealed jerk size ≈0.781966 / 0.746377. Versus sealed snap size ≈0.825545 / 0.789979. Versus sealed crackle size ≈0.861648 / 0.826442. Versus held pop size ≈0.887758 / 0.856625. Pop size was never sealed. Versus seventh size ≈0.909475 / 0.881740. Seventh size was never sealed. Versus eighth size ≈0.927418 / 0.903853. Eighth size was never sealed. Versus ninth size ≈0.941720 / 0.922504. Ninth size was never sealed. Versus tenth size ≈0.954130 / 0.938947. Tenth size was never sealed. Versus eleventh size ≈0.964335 / 0.952562. Eleventh size was never sealed. Versus twelfth size ≈0.973099 / 0.964540. Twelfth size was never sealed. Versus thirteenth size ≈0.980370 / 0.974122. Thirteenth size was never sealed. Versus fourteenth size ≈0.986379 / 0.982034. Fourteenth size was never sealed. Versus fifteenth size ≈0.991096 / 0.988211. Fifteenth size was never sealed. Versus sixteenth size ≈0.994704 / 0.992933. Sixteenth size was never sealed. Versus seventeenth size ≈0.997233 / 0.996263. Seventeenth size was never sealed. Versus eighteenth size ≈0.998885 / 0.998484. Eighteenth size was never sealed. Versus nineteenth size ≈0.999688 / 0.999547. Nineteenth size was never sealed. Pair inversion versus that unsealed nineteenth size form is ≈0.007250 / 0.008400, at or below 0.01. That size form was never sealed. SIZE_FORM_SEALED_HITS was empty. The handed family is the positive twentieth-difference share.

## 成績
Local rerun. Cloud PRESCREEN_FAIL is not this seal. Local gate figures match the cloud screen. Cloud is still not the seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=109 e_is=−0.1379；Clear n_is=26 e_is=+0.1356；Both n_is=117 e_is=−0.1293。XAUUSD H1 Fail n_is=81 e_is=−0.1709；Clear n_is=13 e_is=−0.0064；Both n_is=83 e_is=−0.0952。 No cell has n_is≥50 and e_is>0, so the full 24 stayed closed. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVAC20HTF_PRESCREEN_FAIL` |
| 最佳非過閘 | runner best proxy **0.0** and best cell null. Highest scanned IS proxy ≈**0.0108%/日** `EURUSD-TVAC20HTF-H1-Tvac20Clear-L24-M2-R48-TS48` n_is=26 e_is=+0.1356 e_oos=−0.1032 IS proxy 0.00010797825102425144 OOS proxy −0.00012012949509228716 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-twenty-first-diff-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_twentieth_diff_htf_2026_12_12/`  
local run log：`research/evidence/_tvac20_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false, source `local_npz_cache_force_fetch_false`. Sealed books `EURUSD_M5_6c37ad6319af.npz` and `XAUUSD_M5_d9213a8896ae.npz`. Runner evidence rows point at that sealed cache through the local junction, sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12` and `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, pop, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Twenty-first-diff was not opened.  
PRESCREEN_FAIL does not upgrade claimable.  
Local seal finished 2026-12-12 18:53 HKT.  
Seal commit：`83ef23f5079069b2ed9ccba895ad4d0986833a6c`. The following commit records this SHA. The seal commit is not moved.
