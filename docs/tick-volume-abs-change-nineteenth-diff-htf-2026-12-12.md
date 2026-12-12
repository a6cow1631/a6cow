# tick-volume-abs-change-nineteenth-diff-htf — Track 1 TVAC19

整理時間：2026-12-12 18:38（香港時間 UTC+8）  
Worker：cloud prescreen · Exness M5  
Branch：`cursor/tick-volume-abs-change-nineteenth-diff-htf-3a4a`  
Open tip：handed for the local desk seal  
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
- H1 look=24 has 23 absolute changes, so the nineteenth difference is finite on the prescreen books. H4 look=12 has 11 absolute changes, so the nineteenth difference is not finite under the locked H4 look. The cloud screen did not escalate.
- Modes：Tvac19Fail／Tvac19Clear／Tvac19Both
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud probe on the sealed wave32 books. H1 resample min_children=8. The hold did not fire.
- EURUSD H1：n=8295, median 0.5000, std ≈0.0307, IQR ≈0.0417, near-median share ≈0.255. Not nearly constant.
- XAUUSD H1：n=8285, median 0.5000, std ≈0.0327, IQR ≈0.0417, near-median share ≈0.151. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.
- Geometry recheck used H1 resample min_children=4 and finite-level n 8297 and 8294. The local seal will use that local n.

## Neighbor hold
Cloud H1 unsigned level Spearman / sampled pair inversion. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01. Standing inverse is |Spearman| ≥0.995.
- Versus sealed #1170 ≈−0.0703 / 0.5265 and ≈0.0163 / 0.4939.
- Versus sealed #1168 ≈−0.6738 / 0.8134 and ≈−0.7358 / 0.8372.
- Versus sealed #1167 ≈0.0077 / 0.4970 and ≈0.0057 / 0.5014.
- Versus sealed #1165 ≈0.4542 / 0.2966 and ≈0.5301 / 0.2699.
- Versus sealed #1164 ≈−0.0520 / 0.5209 and ≈−0.0229 / 0.5062.
- Versus sealed #1163 ≈−0.3038 / 0.6265 and ≈−0.3423 / 0.6384.
- Versus sealed #1161 ≈0.0457 / 0.4809 and ≈−0.0009 / 0.5029.
- Versus sealed #1159 ≈0.1251 / 0.4506 and ≈0.2215 / 0.4110.
- Versus sealed #1157 ≈0.0222 / 0.4931 and ≈−0.0426 / 0.5157.
- Versus sealed #1155 ≈−0.0686 / 0.5258 and ≈−0.1114 / 0.5430.
- Versus sealed #1154 ≈−0.0119 / 0.5039 and ≈0.0143 / 0.4946.
- Versus sealed #1151 ≈0.0817 / 0.4690 and ≈0.1058 / 0.4589.
- Versus held pop share ≈0.0336 / 0.4865 and ≈−0.0197 / 0.5076.
- Versus sealed #1150 ≈0.0144 / 0.4933 and ≈−0.0771 / 0.5300.
- Versus sealed #1149 ≈−0.0370 / 0.5150 and ≈0.0209 / 0.4913.
- Versus sealed #1148 ≈−0.0210 / 0.5064 and ≈0.0170 / 0.4948.
- Versus sealed #1147 ≈−0.0709 / 0.5260 and ≈0.1151 / 0.4593.
- Versus sealed #1146 ≈−0.0124 / 0.5041 and ≈−0.0009 / 0.5007.
- Versus sealed #1144 ≈−0.0026 / 0.5004 and ≈−0.0088 / 0.5034.
- Versus held expand share ≈0.0154 / 0.4933 and ≈0.0207 / 0.4915.
- Versus sealed price jerk ≈0.0252 / 0.4886 and ≈−0.0072 / 0.5032.
- Complements of those named series also stayed inside the same gates.
- Spearman stayed below 0.995 and above −0.995. Pair inversion stayed above 0.01 and below 0.99. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- Size form: mean absolute nineteenth difference divided by mean absolute change, then the rolling mean. Spearman versus every sealed size form stayed below 0.995. Versus sealed accel size ≈0.715123 / 0.686458. Versus sealed jerk size ≈0.788484 / 0.757399. Versus sealed snap size ≈0.832189 / 0.800548. Versus sealed crackle size ≈0.868055 / 0.836421. Versus held pop size ≈0.894023 / 0.866110. Pop size was never sealed. Versus twelfth size ≈0.977067 / 0.969989. Twelfth size was never sealed. Versus thirteenth size ≈0.983894 / 0.978957. Thirteenth size was never sealed. Versus fourteenth size ≈0.989290 / 0.986008. Fourteenth size was never sealed. Versus fifteenth size ≈0.993553 / 0.991600. Fifteenth size was never sealed. Versus sixteenth size ≈0.996481 / 0.995383. Sixteenth size was never sealed. Versus seventeenth size ≈0.998591 / 0.998160. Seventeenth size was never sealed. Versus eighteenth size ≈0.999551 / 0.999411. Eighteenth size was never sealed. EURUSD size-form Spearman versus unsealed eighteenth size sits at the standing hold numbers, and EURUSD pair inversion versus that unsealed size form is ≈0.00887, at or below 0.01. That size form was never sealed. SIZE_FORM_SEALED_HITS was empty. The handed family is the positive nineteenth-difference share.

## 成績
Cloud screen. Local rerun on DESKTOP-PKSLKH3 is the seal.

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
cloud run log left uncommitted：`research/evidence/_tvac19_prescreen_run.log`  
Bar caches：wave32, force_fetch=false, source `local_npz_cache_force_fetch_false`. Runner evidence rows point at that sealed cache, sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12` and `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, pop, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Twentieth-diff was not opened.  
PRESCREEN_FAIL does not upgrade claimable.  
Cloud screen finished 2026-12-12 18:38 HKT.  
Screen commit：`8a4cf3810b4d6c36a0c55692dfaa21f89f057cd1`. The following commit records this SHA.
