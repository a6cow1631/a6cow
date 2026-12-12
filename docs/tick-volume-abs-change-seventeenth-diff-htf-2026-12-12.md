# tick-volume-abs-change-seventeenth-diff-htf — Track 1 TVAC17

整理時間：2026-12-12 18:21（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-seventeenth-diff-htf-3a4a`  
Local seal：PRESCREEN_FAIL 0／6. Full 24 was not opened.  
Screen commit：`8374e7b9942a8576d53d2f887070f2d576cb74b4`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1167 TVAC16：local seal PRESCREEN_FAIL 0／6；full 24 stayed closed；accepted head `620be74e03c0bc7df8cfc8ac54e476a66a4b2960`
- Seal SHA `79e36ec5671e8ce24c79af74d98aaeb0ee773486`
- Merge-base of #1167 stayed `a6da19977cf855ce3a154b3aa2676a9967104cef`
- This tip merge-base equals the #1167 head. Git base equals that head.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Sixteenth-diff was not reopened. Fifteenth-diff, fourteenth-diff, thirteenth-diff, twelfth-diff, eleventh-diff, tenth-diff, ninth-diff, eighth-diff, seventh-diff, crackle, snap, jerk, accel, median-time, late-share, trough-lag, peak-lag, and dir-sign-run were not reopened.
- Dir-sign-run stays a held rename of sealed #1135 stay-run. Turn-density stays closed.
- Held tips stay held, including pop, #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- Pop stays held. Its positive sixth-difference share cleared the share gates, but its size form Spearman versus sealed crackle size is ≈0.995665 / 0.995668, at or above 0.995. No pop PR.
- Seventeenth-diff is the positive seventeenth-difference share of absolute tick-volume changes. It is not a rename or rescale of sealed #1167, sealed #1165, sealed #1164, sealed #1163, sealed #1161, sealed #1159, sealed #1157, sealed #1155, sealed #1154, sealed #1151, sealed #1150, sealed #1149, sealed #1148, sealed #1147, held pop share, held expand share, or sealed price jerk.
- The written size-form hold is versus a sealed size form. The size-form hold versus a sealed size form did not fire. The handed family is the positive seventeenth-difference share.

## 機制
- Live series：sign(window close displacement) × share of look-window absolute tick-volume changes whose seventeenth difference is positive.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Seventeenth-diff is the share of those absolute changes where the change in the sixteenth difference is positive.
- Sealed #1167 is the positive sixteenth-difference share of the same absolute changes. Sealed #1165 is the positive fifteenth-difference share. Sealed #1164 is the positive fourteenth-difference share. Sealed #1163 is the positive thirteenth-difference share. Sealed #1161 is the positive twelfth-difference share. Sealed #1159 is the positive eleventh-difference share. Sealed #1157 is the positive tenth-difference share. Sealed #1155 is the positive ninth-difference share. Sealed #1154 is the positive eighth-difference share. Sealed #1151 is the positive seventh-difference share. Sealed #1150 is the positive fifth-difference share. Sealed #1149 is the positive fourth-difference share. Sealed #1148 is the positive third-difference share. Sealed #1147 is the positive second-difference share. Sealed price jerk is the acceleration of log returns. Held pop is the positive sixth-difference share.
- Level is the rolling mean of that share. Floor 0.50.
- `compute_tvac17_z_level` takes that share and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the binomial probe series, maxdiff 0 on EURUSD and on XAUUSD. The same level matches the iterated seventeenth difference, maxdiff 0. Geometry assert GEOM_OK.
- The screened series uses the binomial expansion of the seventeenth difference. Compute requires len(vals) >= 19.
- Modes：Tvac17Fail／Tvac17Clear／Tvac17Both
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Local recheck on the sealed wave32 books. H1 resample min_children=4. The hold did not fire.
- EURUSD H1：n=8297, median 0.5000, std ≈0.0298, IQR ≈0.0417, near-median share ≈0.333. Not nearly constant.
- XAUUSD H1：n=8294, median 0.5000, std ≈0.0329, IQR ≈0.0417, near-median share ≈0.226. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.
- Cloud probe n was 8295 and 8285. Local n is the seal figure.

## Neighbor hold
Local H1 unsigned level Spearman / sampled pair inversion, seed 1168. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01. Standing inverse is |Spearman| ≥0.995. Higher-diff sealed levels matched the iterated-difference series, maxdiff 0.
- Versus sealed #1167 ≈0.0934 / 0.4569 and ≈0.0077 / 0.4974.
- Versus sealed #1165 ≈−0.7038 / 0.8136 and ≈−0.7410 / 0.8235.
- Versus sealed #1164 ≈−0.0883 / 0.5349 and ≈−0.0102 / 0.5041.
- Versus sealed #1163 ≈0.4846 / 0.3020 and ≈0.5329 / 0.2879.
- Versus sealed #1161 ≈0.0574 / 0.4770 and ≈0.0160 / 0.4969.
- Versus sealed #1159 ≈−0.2985 / 0.6238 and ≈−0.3721 / 0.6403.
- Versus sealed #1157 ≈−0.0346 / 0.5103 and ≈−0.0130 / 0.5063.
- Versus sealed #1155 ≈0.1984 / 0.4195 and ≈0.1700 / 0.4369.
- Versus sealed #1154 ≈−0.0346 / 0.5094 and ≈0.0328 / 0.4837.
- Versus sealed #1151 ≈−0.1721 / 0.5659 and ≈−0.1499 / 0.5503.
- Versus held pop share ≈0.0202 / 0.4954 and ≈−0.0110 / 0.5106.
- Versus sealed #1150 ≈0.0415 / 0.4854 and ≈0.1436 / 0.4518.
- Versus sealed #1149 ≈0.0463 / 0.4840 and ≈−0.0271 / 0.5092.
- Versus sealed #1148 ≈0.0357 / 0.4797 and ≈−0.0270 / 0.5080.
- Versus sealed #1147 ≈0.0320 / 0.4890 and ≈−0.0473 / 0.5192.
- Versus sealed #1146 ≈0.0334 / 0.4851 and ≈−0.0109 / 0.5025.
- Versus sealed #1144 ≈0.0284 / 0.4893 and ≈−0.0061 / 0.5016.
- Versus held expand share ≈0.0082 / 0.4979 and ≈−0.0133 / 0.5036.
- Versus sealed price jerk ≈−0.0450 / 0.5166 and ≈0.0641 / 0.4735.
- Complements of those named series also stayed inside the same gates.
- Spearman stayed below 0.995 and above −0.995. Pair inversion stayed above 0.01 and below 0.99. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- Size form recomputed locally: mean absolute seventeenth difference divided by mean absolute change, then the rolling mean. Spearman versus every sealed size form stayed below 0.995. Versus sealed accel size ≈0.734241 / 0.710893. Versus sealed jerk size ≈0.808024 / 0.782935. Versus sealed snap size ≈0.851555 / 0.826042. Versus sealed crackle size ≈0.886594 / 0.861024. Versus held pop size ≈0.911602 / 0.889376. Pop size was never sealed. Versus seventh size ≈0.931939 / 0.912435. Seventh size was never sealed. Versus eighth size ≈0.948129 / 0.932190. Eighth size was never sealed. Versus ninth size ≈0.960860 / 0.948448. Ninth size was never sealed. Versus tenth size ≈0.971347 / 0.962173. Tenth size was never sealed. Versus eleventh size ≈0.979728 / 0.973237. Eleventh size was never sealed. Versus twelfth size ≈0.986392 / 0.982253. Twelfth size was never sealed. Versus thirteenth size ≈0.991668 / 0.989159. Thirteenth size was never sealed. Versus fourteenth size ≈0.995402 / 0.994010. Fourteenth size was never sealed. Versus fifteenth size ≈0.998100 / 0.997540. Fifteenth size was never sealed. Versus sixteenth size ≈0.999406 / 0.999188. Sixteenth size was never sealed. EURUSD size-form Spearman and inversion versus unsealed sixteenth size also sit at the standing hold numbers, and that size form was never sealed. SIZE_FORM_SEALED_HITS was empty. The handed family is the positive seventeenth-difference share.

## 成績
Local rerun. Cloud PRESCREEN_FAIL is not this seal. Local gate figures match the cloud screen. Cloud is still not the seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=111 e_is=−0.2715；Clear n_is=17 e_is=−0.3376；Both n_is=111 e_is=−0.2445。XAUUSD H1 Fail n_is=90 e_is=−0.3158；Clear n_is=11 e_is=−0.4463；Both n_is=90 e_is=−0.3158。 No cell has n_is≥50 and e_is>0, so the full 24 stayed closed. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVAC17HTF_PRESCREEN_FAIL` |
| 最佳非過閘 | proxy ≈**0.0603%/日** `XAUUSD-TVAC17HTF-H1-Tvac17Clear-L24-M2-R48-TS48` n_is=11 e_is=−0.4463 e_oos=+1.7182 proxy 0.0006027920372630954 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-eighteenth-diff-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_seventeenth_diff_htf_2026_12_12/`  
local run log：`research/evidence/_tvac17_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false, source `local_npz_cache_force_fetch_false`. Sealed books `EURUSD_M5_6c37ad6319af.npz` and `XAUUSD_M5_d9213a8896ae.npz`. Runner evidence rows point at that sealed cache through the local junction, sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12` and `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, pop, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Eighteenth-diff was not opened.  
PRESCREEN_FAIL does not upgrade claimable.  
Local seal finished 2026-12-12 18:21 HKT.  
Seal commit：`0f1f90e2b061dca6227a639e127409c27121ad31`. The following commit records this SHA. The seal commit is not moved.
