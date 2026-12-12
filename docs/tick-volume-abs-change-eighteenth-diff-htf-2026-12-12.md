# tick-volume-abs-change-eighteenth-diff-htf — Track 1 TVAC18

整理時間：2026-12-12 18:32（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-eighteenth-diff-htf-3a4a`  
Local seal：PRESCREEN_FAIL 0／6. Full 24 was not opened.  
Screen commit：`03ad412a17df30e4dc1463cf776b2ae2b6d752e1`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1168 TVAC17：local seal PRESCREEN_FAIL 0／6；full 24 stayed closed；accepted head `ecd6504a60a9f488f840168fd84f956bdcef8214`
- Seal SHA `0f1f90e2b061dca6227a639e127409c27121ad31`
- Merge-base of #1168 stayed `620be74e03c0bc7df8cfc8ac54e476a66a4b2960`
- This tip merge-base equals the #1168 head. Git base equals that head.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Seventeenth-diff was not reopened. Sixteenth-diff, fifteenth-diff, fourteenth-diff, thirteenth-diff, twelfth-diff, eleventh-diff, tenth-diff, ninth-diff, eighth-diff, seventh-diff, crackle, snap, jerk, accel, median-time, late-share, trough-lag, peak-lag, and dir-sign-run were not reopened.
- Dir-sign-run stays a held rename of sealed #1135 stay-run. Turn-density stays closed.
- Held tips stay held, including pop, #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- Pop stays held. Its positive sixth-difference share cleared the share gates, but its size form Spearman versus sealed crackle size is ≈0.995665 / 0.995668, at or above 0.995. No pop PR.
- Eighteenth-diff is the positive eighteenth-difference share of absolute tick-volume changes. It is not a rename or rescale of sealed #1168, sealed #1167, sealed #1165, sealed #1164, sealed #1163, sealed #1161, sealed #1159, sealed #1157, sealed #1155, sealed #1154, sealed #1151, sealed #1150, sealed #1149, sealed #1148, sealed #1147, held pop share, held expand share, or sealed price jerk.
- The written size-form hold is versus a sealed size form. The size-form hold versus a sealed size form did not fire. The handed family is the positive eighteenth-difference share.

## 機制
- Live series：sign(window close displacement) × share of look-window absolute tick-volume changes whose eighteenth difference is positive.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Eighteenth-diff is the share of those absolute changes where the change in the seventeenth difference is positive.
- Sealed #1168 is the positive seventeenth-difference share of the same absolute changes. Sealed #1167 is the positive sixteenth-difference share. Sealed #1165 is the positive fifteenth-difference share. Sealed #1164 is the positive fourteenth-difference share. Sealed #1163 is the positive thirteenth-difference share. Sealed #1161 is the positive twelfth-difference share. Sealed #1159 is the positive eleventh-difference share. Sealed #1157 is the positive tenth-difference share. Sealed #1155 is the positive ninth-difference share. Sealed #1154 is the positive eighth-difference share. Sealed #1151 is the positive seventh-difference share. Sealed #1150 is the positive fifth-difference share. Sealed #1149 is the positive fourth-difference share. Sealed #1148 is the positive third-difference share. Sealed #1147 is the positive second-difference share. Sealed price jerk is the acceleration of log returns. Held pop is the positive sixth-difference share.
- Level is the rolling mean of that share. Floor 0.50.
- `compute_tvac18_z_level` takes that share and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the binomial probe series, maxdiff 0 on EURUSD and on XAUUSD. The same level matches the iterated eighteenth difference, maxdiff 0. Geometry assert GEOM_OK.
- The screened series uses the binomial expansion of the eighteenth difference. Compute requires len(vals) >= 20.
- Modes：Tvac18Fail／Tvac18Clear／Tvac18Both
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Local recheck on the sealed wave32 books. H1 resample min_children=4. The hold did not fire.
- EURUSD H1：n=8297, median 0.5000, std ≈0.0295, IQR ≈0.0333, near-median share ≈0.383. Not nearly constant.
- XAUUSD H1：n=8294, median 0.5000, std ≈0.0330, IQR ≈0.0500, near-median share ≈0.252. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.
- Cloud probe n was 8295 and 8285. Local n is the seal figure.

## Neighbor hold
Local H1 unsigned level Spearman / sampled pair inversion, seed 1170. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01. Standing inverse is |Spearman| ≥0.995. Higher-diff sealed levels matched the iterated-difference series, maxdiff 0.
- Versus sealed #1168 ≈−0.0358 / 0.5187 and ≈−0.0030 / 0.5002.
- Versus sealed #1167 ≈−0.7535 / 0.8450 and ≈−0.7167 / 0.8071.
- Versus sealed #1165 ≈0.0101 / 0.4888 and ≈0.0523 / 0.4793.
- Versus sealed #1164 ≈0.5412 / 0.2703 and ≈0.4983 / 0.3033.
- Versus sealed #1163 ≈−0.0130 / 0.5108 and ≈−0.0569 / 0.5232.
- Versus sealed #1161 ≈−0.3275 / 0.6357 and ≈−0.2932 / 0.6097.
- Versus sealed #1159 ≈0.0395 / 0.4794 and ≈0.0410 / 0.4830.
- Versus sealed #1157 ≈0.1993 / 0.4205 and ≈0.1984 / 0.4294.
- Versus sealed #1155 ≈0.0050 / 0.5006 and ≈−0.0562 / 0.5312.
- Versus sealed #1154 ≈−0.1091 / 0.5398 and ≈−0.1305 / 0.5451.
- Versus sealed #1151 ≈0.0041 / 0.4937 and ≈0.0979 / 0.4594.
- Versus held pop share ≈−0.0121 / 0.5065 and ≈0.0838 / 0.4713.
- Versus sealed #1150 ≈0.0290 / 0.4919 and ≈−0.0422 / 0.5166.
- Versus sealed #1149 ≈0.0040 / 0.4958 and ≈0.0189 / 0.4939.
- Versus sealed #1148 ≈−0.0611 / 0.5252 and ≈0.0364 / 0.4841.
- Versus sealed #1147 ≈−0.0070 / 0.4927 and ≈0.0311 / 0.4895.
- Versus sealed #1146 ≈−0.0476 / 0.5252 and ≈−0.0160 / 0.5061.
- Versus sealed #1144 ≈−0.0375 / 0.5237 and ≈−0.0061 / 0.5002.
- Versus held expand share ≈0.0115 / 0.5011 and ≈−0.0709 / 0.5294.
- Versus sealed price jerk ≈0.1276 / 0.4488 and ≈−0.0245 / 0.5101.
- Complements of those named series also stayed inside the same gates.
- Spearman stayed below 0.995 and above −0.995. Pair inversion stayed above 0.01 and below 0.99. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- Size form recomputed locally: mean absolute eighteenth difference divided by mean absolute change, then the rolling mean. Spearman versus every sealed size form stayed below 0.995. Versus sealed accel size ≈0.724952 / 0.697954. Versus sealed jerk size ≈0.798621 / 0.770100. Versus sealed snap size ≈0.842249 / 0.813223. Versus sealed crackle size ≈0.877747 / 0.848940. Versus held pop size ≈0.903184 / 0.877903. Pop size was never sealed. Versus seventh size ≈0.924069 / 0.901815. Seventh size was never sealed. Versus eighth size ≈0.940951 / 0.922412. Eighth size was never sealed. Versus ninth size ≈0.954252 / 0.939619. Ninth size was never sealed. Versus tenth size ≈0.965534 / 0.954357. Tenth size was never sealed. Versus eleventh size ≈0.974532 / 0.966357. Eleventh size was never sealed. Versus twelfth size ≈0.982080 / 0.976565. Twelfth size was never sealed. Versus thirteenth size ≈0.988009 / 0.984359. Thirteenth size was never sealed. Versus fourteenth size ≈0.992729 / 0.990534. Fourteenth size was never sealed. Versus fifteenth size ≈0.996044 / 0.994835. Fifteenth size was never sealed. Versus sixteenth size ≈0.998378 / 0.997874. Sixteenth size was never sealed. Versus seventeenth size ≈0.999525 / 0.999352. Seventeenth size was never sealed. EURUSD size-form Spearman and inversion versus unsealed seventeenth size also sit at the standing hold numbers, and that size form was never sealed. SIZE_FORM_SEALED_HITS was empty. The handed family is the positive eighteenth-difference share.

## 成績
Local rerun. Cloud PRESCREEN_FAIL is not this seal. Local gate figures match the cloud screen. Cloud is still not the seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=110 e_is=−0.0433；Clear n_is=19 e_is=−0.5284；Both n_is=112 e_is=−0.0365。XAUUSD H1 Fail n_is=85 e_is=−0.1861；Clear n_is=6 e_is=−0.5495；Both n_is=85 e_is=−0.1861。 No cell has n_is≥50 and e_is>0, so the full 24 stayed closed. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVAC18HTF_PRESCREEN_FAIL` |
| 最佳非過閘 | proxy ≈**0.0569%/日** `XAUUSD-TVAC18HTF-H1-Tvac18Both-L24-M2-R48-TS48` n_is=85 e_is=−0.1861 e_oos=+0.1621 proxy 0.0005688121824534478 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-nineteenth-diff-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_eighteenth_diff_htf_2026_12_12/`  
local run log：`research/evidence/_tvac18_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false, source `local_npz_cache_force_fetch_false`. Sealed books `EURUSD_M5_6c37ad6319af.npz` and `XAUUSD_M5_d9213a8896ae.npz`. Runner evidence rows point at that sealed cache through the local junction, sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12` and `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, pop, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Nineteenth-diff was not opened.  
PRESCREEN_FAIL does not upgrade claimable.  
Local seal finished 2026-12-12 18:32 HKT.  
Seal commit：`c9ea0f3cb24758387920e77fc05983400b96313a`. The following commit records this SHA. The seal commit is not moved.
