# tick-volume-abs-change-nineteenth-diff-htf — Track 1 TVAC19

整理時間：2026-12-12 18:43（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-nineteenth-diff-htf-3a4a`  
Local seal：PRESCREEN_FAIL 0／6. Full 24 was not opened.  
Screen commit：`8a4cf3810b4d6c36a0c55692dfaa21f89f057cd1`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1170 TVAC18：local seal PRESCREEN_FAIL 0／6；full 24 stayed closed；accepted head `944a4a8094ab95a906acf03e6fa985fe3b75e38c`
- Seal SHA `c9ea0f3cb24758387920e77fc05983400b96313a`
- Merge-base of #1170 stayed `ecd6504a60a9f488f840168fd84f956bdcef8214`
- This tip merge-base equals the #1170 head. Git base equals that head.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Eighteenth-diff was not reopened. Seventeenth-diff, sixteenth-diff, fifteenth-diff, fourteenth-diff, thirteenth-diff, twelfth-diff, eleventh-diff, tenth-diff, ninth-diff, eighth-diff, seventh-diff, crackle, snap, jerk, accel, median-time, late-share, trough-lag, peak-lag, and dir-sign-run were not reopened.
- Dir-sign-run stays a held rename of sealed #1135 stay-run. Turn-density stays closed.
- Held tips stay held, including pop, #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- Pop stays held. Its positive sixth-difference share cleared the share gates, but its size form Spearman versus sealed crackle size is ≈0.995665 / 0.995668, at or above 0.995. No pop PR.
- Nineteenth-diff is the positive nineteenth-difference share of absolute tick-volume changes. It is not a rename or rescale of sealed #1170, sealed #1168, sealed #1167, sealed #1165, sealed #1164, sealed #1163, sealed #1161, sealed #1159, sealed #1157, sealed #1155, sealed #1154, sealed #1151, sealed #1150, sealed #1149, sealed #1148, sealed #1147, held pop share, held expand share, or sealed price jerk.
- The written size-form hold is versus a sealed size form. The size-form hold versus a sealed size form did not fire. The handed family is the positive nineteenth-difference share.

## 機制
- Live series：sign(window close displacement) × share of look-window absolute tick-volume changes whose nineteenth difference is positive.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Nineteenth-diff is the share of those absolute changes where the change in the eighteenth difference is positive.
- Sealed #1170 is the positive eighteenth-difference share of the same absolute changes. Sealed #1168 is the positive seventeenth-difference share. Sealed #1167 is the positive sixteenth-difference share. Sealed #1165 is the positive fifteenth-difference share. Sealed #1164 is the positive fourteenth-difference share. Sealed #1163 is the positive thirteenth-difference share. Sealed #1161 is the positive twelfth-difference share. Sealed #1159 is the positive eleventh-difference share. Sealed #1157 is the positive tenth-difference share. Sealed #1155 is the positive ninth-difference share. Sealed #1154 is the positive eighth-difference share. Sealed #1151 is the positive seventh-difference share. Sealed #1150 is the positive fifth-difference share. Sealed #1149 is the positive fourth-difference share. Sealed #1148 is the positive third-difference share. Sealed #1147 is the positive second-difference share. Sealed price jerk is the acceleration of log returns. Held pop is the positive sixth-difference share.
- Level is the rolling mean of that share. Floor 0.50.
- `compute_tvac19_z_level` takes that share and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the binomial probe series, maxdiff 0 on EURUSD and on XAUUSD. The same level matches the iterated nineteenth difference, maxdiff 0. Geometry assert GEOM_OK.
- The screened series uses the binomial expansion of the nineteenth difference. Compute requires len(vals) >= 21.
- H1 look=24 has 23 absolute changes, so the nineteenth difference is finite on the prescreen books. H4 look=12 has 11 absolute changes, so the nineteenth difference is not finite under the locked H4 look. The local screen did not escalate.
- Modes：Tvac19Fail／Tvac19Clear／Tvac19Both
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Local recheck on the sealed wave32 books. H1 resample min_children=4. The hold did not fire.
- EURUSD H1：n=8297, median 0.5000, std ≈0.0306, IQR ≈0.0417, near-median share ≈0.256. Not nearly constant.
- XAUUSD H1：n=8294, median 0.5000, std ≈0.0328, IQR ≈0.0417, near-median share ≈0.148. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.
- Cloud probe n was 8295 and 8285. Local n is the seal figure.

## Neighbor hold
Local H1 unsigned level Spearman / sampled pair inversion, seed 1172. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01. Standing inverse is |Spearman| ≥0.995. Higher-diff sealed levels matched the iterated-difference series, maxdiff 0.
- Versus sealed #1170 ≈−0.0532 / 0.5213 and ≈0.0195 / 0.4842.
- Versus sealed #1168 ≈−0.6828 / 0.8076 and ≈−0.7407 / 0.8397.
- Versus sealed #1167 ≈−0.0018 / 0.4995 and ≈0.0003 / 0.5052.
- Versus sealed #1165 ≈0.4603 / 0.2970 and ≈0.5370 / 0.2699.
- Versus sealed #1164 ≈−0.0537 / 0.5177 and ≈−0.0150 / 0.4996.
- Versus sealed #1163 ≈−0.3022 / 0.6196 and ≈−0.3454 / 0.6399.
- Versus sealed #1161 ≈0.0516 / 0.4784 and ≈−0.0038 / 0.5046.
- Versus sealed #1159 ≈0.1174 / 0.4531 and ≈0.2284 / 0.4138.
- Versus sealed #1157 ≈0.0160 / 0.4995 and ≈−0.0428 / 0.5155.
- Versus sealed #1155 ≈−0.0614 / 0.5224 and ≈−0.1063 / 0.5444.
- Versus sealed #1154 ≈−0.0098 / 0.5055 and ≈0.0212 / 0.4931.
- Versus sealed #1151 ≈0.0792 / 0.4687 and ≈0.1106 / 0.4580.
- Versus held pop share ≈0.0334 / 0.4880 and ≈−0.0243 / 0.5110.
- Versus sealed #1150 ≈0.0170 / 0.4925 and ≈−0.0763 / 0.5347.
- Versus sealed #1149 ≈−0.0326 / 0.5114 and ≈0.0209 / 0.4916.
- Versus sealed #1148 ≈−0.0194 / 0.5066 and ≈0.0160 / 0.4880.
- Versus sealed #1147 ≈−0.0723 / 0.5242 and ≈0.1037 / 0.4639.
- Versus sealed #1146 ≈−0.0113 / 0.4983 and ≈0.0010 / 0.5009.
- Versus sealed #1144 ≈−0.0016 / 0.4942 and ≈−0.0061 / 0.5006.
- Versus held expand share ≈0.0191 / 0.4918 and ≈0.0151 / 0.4875.
- Versus sealed price jerk ≈0.0286 / 0.4885 and ≈−0.0123 / 0.5043.
- Complements of those named series also stayed inside the same gates.
- Spearman stayed below 0.995 and above −0.995. Pair inversion stayed above 0.01 and below 0.99. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- Size form recomputed locally: mean absolute nineteenth difference divided by mean absolute change, then the rolling mean. Spearman versus every sealed size form stayed below 0.995. Versus sealed accel size ≈0.715842 / 0.685912. Versus sealed jerk size ≈0.789314 / 0.757398. Versus sealed snap size ≈0.832899 / 0.800924. Versus sealed crackle size ≈0.868767 / 0.836877. Versus held pop size ≈0.894622 / 0.866588. Pop size was never sealed. Versus seventh size ≈0.915981 / 0.891102. Seventh size was never sealed. Versus eighth size ≈0.933473 / 0.912557. Eighth size was never sealed. Versus ninth size ≈0.947383 / 0.930547. Ninth size was never sealed. Versus tenth size ≈0.959273 / 0.946227. Tenth size was never sealed. Versus eleventh size ≈0.969028 / 0.959159. Eleventh size was never sealed. Versus twelfth size ≈0.977212 / 0.970283. Twelfth size was never sealed. Versus thirteenth size ≈0.983993 / 0.979160. Thirteenth size was never sealed. Versus fourteenth size ≈0.989355 / 0.986157. Fourteenth size was never sealed. Versus fifteenth size ≈0.993592 / 0.991676. Fifteenth size was never sealed. Versus sixteenth size ≈0.996503 / 0.995424. Sixteenth size was never sealed. Versus seventeenth size ≈0.998600 / 0.998173. Seventeenth size was never sealed. Versus eighteenth size ≈0.999554 / 0.999411. Eighteenth size was never sealed. EURUSD size-form Spearman versus unsealed eighteenth size sits at the standing hold numbers. EURUSD pair inversion versus that unsealed size form is ≈0.010050. That size form was never sealed. SIZE_FORM_SEALED_HITS was empty. The handed family is the positive nineteenth-difference share.

## 成績
Local rerun. Cloud PRESCREEN_FAIL is not this seal. Local gate figures match the cloud screen. Cloud is still not the seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=106 e_is=−0.0621；Clear n_is=17 e_is=−0.6831；Both n_is=107 e_is=−0.0651。XAUUSD H1 Fail n_is=102 e_is=−0.0088；Clear n_is=13 e_is=+0.0673；Both n_is=102 e_is=−0.0088。 No cell has n_is≥50 and e_is>0, so the full 24 stayed closed. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVAC19HTF_PRESCREEN_FAIL` |
| 最佳非過閘 | proxy ≈**0.0299%/日** `XAUUSD-TVAC19HTF-H1-Tvac19Clear-L24-M2-R48-TS48` n_is=13 e_is=+0.0673 e_oos=+0.6390 proxy 0.0002988802093820556 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-twentieth-diff-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_nineteenth_diff_htf_2026_12_12/`  
local run log：`research/evidence/_tvac19_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false, source `local_npz_cache_force_fetch_false`. Sealed books `EURUSD_M5_6c37ad6319af.npz` and `XAUUSD_M5_d9213a8896ae.npz`. Runner evidence rows point at that sealed cache through the local junction, sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12` and `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, pop, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Twentieth-diff was not opened.  
PRESCREEN_FAIL does not upgrade claimable.  
Local seal finished 2026-12-12 18:43 HKT.  
Seal commit：`b257a0075c0f0cb284be056e8cc56badb5178962`. The following commit records this SHA. The seal commit is not moved.
