# tick-volume-abs-change-tenth-diff-htf — Track 1 TVAC10

整理時間：2026-12-12 17:11（香港時間 UTC+8）  
Worker：cloud prescreen · Exness M5  
Branch：`cursor/tick-volume-abs-change-tenth-diff-htf-3a4a`  
Open tip：handed for the local desk seal  
Screen commit：`0dd24b15b8d6121c879ec9addd3c3abe1a951ac2`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud ZERO_FAMILY_EXHAUSTED is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1155 TVAC9：local seal PRESCREEN_FAIL 0／6；accepted head `e6d0b589c413a5678516c90d2642f94ea3733fb7`
- Seal SHA `103101a19c14b41a25707246718d482701e2d893`
- Merge-base of #1155 stayed `616c40e7178586c0a2bfa3b8b2a3cf89e8c8febf`
- This tip merge-base equals the #1155 head. Git base equals that head.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Ninth-diff was not reopened. Eighth-diff, seventh-diff, crackle, snap, jerk, accel, median-time, late-share, trough-lag, peak-lag, and dir-sign-run were not reopened.
- Dir-sign-run stays a held rename of sealed #1135 stay-run. Turn-density stays closed.
- Held tips stay held, including pop, #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- Pop stays held. Its positive sixth-difference share cleared the share gates, but its size form Spearman versus sealed crackle size is ≈0.995665 / 0.995668, at or above 0.995. No pop PR.
- Tenth-diff is the positive tenth-difference share of absolute tick-volume changes. It is not a rename or rescale of sealed #1155, sealed #1154, sealed #1151, sealed #1150, sealed #1149, sealed #1148, sealed #1147, held pop share, held expand share, or sealed price jerk.
- The tenth size form Spearman versus sealed crackle size is ≈0.959958 / 0.957330, below 0.995. Versus sealed snap size ≈0.933507 / 0.931783. Versus sealed jerk size ≈0.894225 / 0.895991. Versus sealed accel size ≈0.824228 / 0.827529. Versus ninth size ≈0.998605 / 0.998295. Ninth size was never sealed. Versus eighth size ≈0.995346 / 0.994449. Eighth size was never sealed. Versus seventh size ≈0.988349 / 0.986475. Seventh size was never sealed. The written size-form hold is versus a sealed size form. The size-form hold versus a sealed size form did not fire. The handed family is the positive tenth-difference share.

## 機制
- Live series：sign(window close displacement) × share of look-window absolute tick-volume changes whose tenth difference is positive.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Tenth-diff is the share of those absolute changes where the change in the ninth difference is positive.
- Sealed #1155 is the positive ninth-difference share of the same absolute changes. Sealed #1154 is the positive eighth-difference share. Sealed #1151 is the positive seventh-difference share. Sealed #1150 is the positive fifth-difference share. Sealed #1149 is the positive fourth-difference share. Sealed #1148 is the positive third-difference share. Sealed #1147 is the positive second-difference share. Sealed price jerk is the acceleration of log returns. Held pop is the positive sixth-difference share.
- Level is the rolling mean of that share. Floor 0.50.
- `compute_tvac10_z_level` takes that share and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0. Geometry assert GEOM_OK.
- Modes：Tvac10Fail／Tvac10Clear／Tvac10Both

## Rolling level
Cloud recheck on the sealed wave32 books. H1 resample. The hold did not fire.
- EURUSD H1：n=8295, median ≈0.5000, std ≈0.0327, IQR ≈0.0417, near-median share ≈0.302. Not nearly constant.
- XAUUSD H1：n=8285, median ≈0.5064, std ≈0.0372, IQR ≈0.0513, near-median share ≈0.219. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.

## Neighbor hold
Cloud H1 unsigned level Spearman / sampled pair inversion. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01. Standing inverse is |Spearman| ≥0.995.
- Versus sealed #1155 ≈−0.0812 / 0.5294 and ≈−0.0081 / 0.5021.
- Versus sealed #1154 ≈−0.6047 / 0.7337 and ≈−0.7190 / 0.7826.
- Versus sealed #1151 ≈0.0455 / 0.4837 and ≈−0.0234 / 0.5083.
- Versus held pop share ≈0.3106 / 0.3880 and ≈0.4576 / 0.3353.
- Versus sealed #1150 ≈−0.0410 / 0.5146 and ≈−0.0098 / 0.5036.
- Versus sealed #1149 ≈−0.1510 / 0.5522 and ≈−0.1352 / 0.5465.
- Versus sealed #1148 ≈0.0376 / 0.4873 and ≈−0.0047 / 0.5017.
- Versus sealed #1147 ≈0.0757 / 0.4742 and ≈0.0297 / 0.4903.
- Versus sealed #1146 ≈0.0003 / 0.5002 and ≈0.0292 / 0.4900.
- Versus sealed #1144 ≈−0.0106 / 0.5041 and ≈0.0215 / 0.4929.
- Versus held expand share ≈0.0130 / 0.4952 and ≈0.0079 / 0.4970.
- Versus sealed price jerk ≈0.0929 / 0.4678 and ≈0.0300 / 0.4897.
- Spearman stayed below 0.995 and above −0.995. Pair inversion stayed above 0.01 and below 0.99. The inverse and complement gates do not fire. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- The alternate size form, mean absolute tenth difference divided by mean absolute change, stayed below Spearman 0.995 versus every sealed size form. Versus sealed crackle size ≈0.959958 / 0.957330. Versus snap size ≈0.933507 / 0.931783. Versus jerk size ≈0.894225 / 0.895991. Versus accel size ≈0.824228 / 0.827529. Versus held pop size ≈0.977191 / 0.974831. Pop size was never sealed. Versus ninth size ≈0.998605 / 0.998295. Ninth size was never sealed. Versus eighth size ≈0.995346 / 0.994449. Eighth size was never sealed. Versus seventh size ≈0.988349 / 0.986475. Seventh size was never sealed. The handed family is the positive tenth-difference share.

## 成績
Cloud rerun. This is not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=104 e_is=−0.2625；Clear n_is=15 e_is=−0.4447；Both n_is=105 e_is=−0.2139。XAUUSD H1 Fail n_is=106 e_is=+0.0349；Clear n_is=24 e_is=−0.3972；Both n_is=111 e_is=+0.0636。 XAUUSD Fail and XAUUSD Both have n_is≥50 and e_is>0. |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_TVAC10HTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘 | proxy ≈**0.0251%/日** `GBPUSD-TVAC10HTF-H1-Tvac10Fail-L24-M2-R48-TS48` n_is=109 e_is=−0.3430 e_oos=+0.1138 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-eleventh-diff-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_tenth_diff_htf_2026_12_12/`  
cloud run log：`research/evidence/_tvac10_prescreen_run.log`  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, pop, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Eleventh-diff was not opened.  
ZERO_FAMILY_EXHAUSTED does not upgrade claimable.
