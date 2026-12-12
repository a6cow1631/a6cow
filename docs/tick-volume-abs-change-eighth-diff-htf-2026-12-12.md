# tick-volume-abs-change-eighth-diff-htf — Track 1 TVAC8

整理時間：2026-12-12 16:58（香港時間 UTC+8）  
Worker：cloud prescreen · Exness M5  
Branch：`cursor/tick-volume-abs-change-eighth-diff-htf-3a4a`  
Open tip：handed for the local desk seal  
Screen commit：`1fea2b02d09396568918fe37879fbfbbf5a0cb02`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1151 TVAC7：local seal PRESCREEN_FAIL 0／6；accepted head `d7d13486ec78ce7d6eead8fb612ad86b41770051`
- Seal SHA `5fd6baf8233503c24798d2e0c5e704b82d66809b`
- Merge-base of #1151 stayed `765aefaebdcd0e97b252797110608fe96fb48ef0`
- This tip merge-base equals the #1151 head. Git base equals that head.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Seventh-diff was not reopened. Crackle, snap, jerk, accel, median-time, late-share, trough-lag, peak-lag, and dir-sign-run were not reopened.
- Dir-sign-run stays a held rename of sealed #1135 stay-run. Turn-density stays closed.
- Held tips stay held, including pop, #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- Pop stays held. Its positive sixth-difference share cleared the share gates, but its size form Spearman versus sealed crackle size is ≈0.995665 / 0.995668, at or above 0.995. No pop PR.
- Eighth-diff is the positive eighth-difference share of absolute tick-volume changes. It is not a rename or rescale of sealed #1151, sealed #1150, sealed #1149, sealed #1148, sealed #1147, held pop share, held expand share, or sealed price jerk.
- The eighth size form Spearman versus sealed crackle size is ≈0.980404 / 0.980302, below 0.995. Versus sealed snap size ≈0.959916 / 0.961181. Versus sealed jerk size ≈0.925588 / 0.930191. Versus sealed accel size ≈0.860007 / 0.866463. Versus seventh size ≈0.997755 / 0.997508. Seventh size was never sealed. The written size-form hold is versus a sealed size form. The size-form hold versus a sealed size form did not fire. The handed family is the positive eighth-difference share.

## 機制
- Live series：sign(window close displacement) × share of look-window absolute tick-volume changes whose eighth difference is positive.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Eighth-diff is the share of those absolute changes where the change in the seventh difference is positive.
- Sealed #1151 is the positive seventh-difference share of the same absolute changes. Sealed #1150 is the positive fifth-difference share. Sealed #1149 is the positive fourth-difference share. Sealed #1148 is the positive third-difference share. Sealed #1147 is the positive second-difference share. Sealed price jerk is the acceleration of log returns. Held pop is the positive sixth-difference share.
- Level is the rolling mean of that share. Floor 0.50.
- `compute_tvac8_z_level` takes that share and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0. Geometry assert GEOM_OK.
- Modes：Tvac8Fail／Tvac8Clear／Tvac8Both

## Rolling level
Cloud recheck on the sealed wave32 books. H1 resample. The hold did not fire.
- EURUSD H1：n=8295, median ≈0.4972, std ≈0.0349, IQR ≈0.0472, near-median share ≈0.246. Not nearly constant.
- XAUUSD H1：n=8285, median ≈0.4972, std ≈0.0370, IQR ≈0.0500, near-median share ≈0.193. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.

## Neighbor hold
Cloud H1 unsigned level Spearman / sampled pair inversion. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01. Standing inverse is |Spearman| ≥0.995.
- Versus sealed #1151 ≈−0.0311 / 0.5105 and ≈−0.0077 / 0.5028.
- Versus sealed #1150 ≈0.0326 / 0.4887 and ≈−0.0147 / 0.5053.
- Versus held pop share ≈−0.5698 / 0.7142 and ≈−0.6766 / 0.7597.
- Versus sealed #1149 ≈0.2771 / 0.4034 and ≈0.2643 / 0.4083.
- Versus sealed #1148 ≈−0.0221 / 0.5078 and ≈0.0233 / 0.4923.
- Versus sealed #1147 ≈−0.0566 / 0.5193 and ≈−0.0779 / 0.5273.
- Versus sealed #1146 ≈−0.0266 / 0.5091 and ≈0.0225 / 0.4922.
- Versus sealed #1144 ≈−0.0168 / 0.5056 and ≈0.0162 / 0.4942.
- Versus held expand share ≈−0.0713 / 0.5243 and ≈−0.0475 / 0.5160.
- Versus sealed price jerk ≈−0.0309 / 0.5107 and ≈0.0101 / 0.4969.
- Spearman stayed below 0.995 and above −0.995. Pair inversion stayed above 0.01 and below 0.99. The inverse and complement gates do not fire. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- The alternate size form, mean absolute eighth difference divided by mean absolute change, stayed below Spearman 0.995 versus every sealed size form. Versus sealed crackle size ≈0.980404 / 0.980302. Versus snap size ≈0.959916 / 0.961181. Versus jerk size ≈0.925588 / 0.930191. Versus accel size ≈0.860007 / 0.866463. Versus held pop size ≈0.992536 / 0.992254. Pop size was never sealed. Versus seventh size ≈0.997755 / 0.997508. Seventh size was never sealed. The handed family is the positive eighth-difference share.

## 成績
Cloud rerun. This is not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=105 e_is=−0.1135；Clear n_is=24 e_is=−0.3275；Both n_is=109 e_is=−0.1120。XAUUSD H1 Fail n_is=99 e_is=−0.1230；Clear n_is=15 e_is=−0.4495；Both n_is=101 e_is=−0.2943。 No cell has n_is≥50 and e_is>0. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVAC8HTF_PRESCREEN_FAIL` |
| 最佳非過閘 | proxy ≈**0.0088%/日** `XAUUSD-TVAC8HTF-H1-Tvac8Clear-L24-M2-R48-TS48` n_is=15 e_is=−0.4495 e_oos=+0.2520 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-ninth-diff-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_eighth_diff_htf_2026_12_12/`  
cloud run log：`research/evidence/_tvac8_prescreen_run.log`  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, pop, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Ninth-diff was not opened.  
PRESCREEN_FAIL does not upgrade claimable.
