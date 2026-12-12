# tick-volume-abs-change-fourteenth-diff-htf — Track 1 TVAC14

整理時間：2026-12-12 17:52（香港時間 UTC+8）  
Worker：cloud prescreen · Exness M5  
Branch：`cursor/tick-volume-abs-change-fourteenth-diff-htf-3a4a`  
Open tip：handed for the local desk seal  
Screen commit：`280ef8bab569132222910535c1c23d4f6bb3d5d7`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud ZERO_FAMILY_EXHAUSTED is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1163 TVAC13：local seal PRESCREEN_FAIL 0／6；accepted head `9e0a263160a78a1f50bea1a6eb478471ae20652b`
- Seal SHA `7e10a0ada25ae36b4c983f5fa9905f227febf623`
- Merge-base of #1163 stayed `eb909cde1fab322e7d0cb142fdcbdb2e6790860c`
- This tip merge-base equals the #1163 head. Git base equals that head.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Thirteenth-diff was not reopened. Twelfth-diff, eleventh-diff, tenth-diff, ninth-diff, eighth-diff, seventh-diff, crackle, snap, jerk, accel, median-time, late-share, trough-lag, peak-lag, and dir-sign-run were not reopened.
- Dir-sign-run stays a held rename of sealed #1135 stay-run. Turn-density stays closed.
- Held tips stay held, including pop, #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- Pop stays held. Its positive sixth-difference share cleared the share gates, but its size form Spearman versus sealed crackle size is ≈0.995665 / 0.995668, at or above 0.995. No pop PR.
- Fourteenth-diff is the positive fourteenth-difference share of absolute tick-volume changes. It is not a rename or rescale of sealed #1163, sealed #1161, sealed #1159, sealed #1157, sealed #1155, sealed #1154, sealed #1151, sealed #1150, sealed #1149, sealed #1148, sealed #1147, held pop share, held expand share, or sealed price jerk.
- The fourteenth size form Spearman versus sealed crackle size is ≈0.916748 / 0.902322, below 0.995. Versus sealed snap size ≈0.883855 / 0.869778. Versus sealed jerk size ≈0.840818 / 0.829042. Versus sealed accel size ≈0.767239 / 0.757126. Versus thirteenth size ≈0.999170 / 0.998914. Thirteenth size was never sealed. Versus twelfth size ≈0.997344 / 0.996531. Twelfth size was never sealed. Versus eleventh size ≈0.993647 / 0.991561. Eleventh size was never sealed. Versus tenth size ≈0.988447 / 0.984745. Tenth size was never sealed. Versus ninth size ≈0.980890 / 0.975095. Ninth size was never sealed. Versus eighth size ≈0.970969 / 0.962709. Eighth size was never sealed. Versus seventh size ≈0.957565 / 0.946849. Seventh size was never sealed. Versus held pop size ≈0.939747 / 0.927217. Pop size was never sealed. The written size-form hold is versus a sealed size form. The size-form hold versus a sealed size form did not fire. The handed family is the positive fourteenth-difference share.

## 機制
- Live series：sign(window close displacement) × share of look-window absolute tick-volume changes whose fourteenth difference is positive.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Fourteenth-diff is the share of those absolute changes where the change in the thirteenth difference is positive.
- Sealed #1163 is the positive thirteenth-difference share of the same absolute changes. Sealed #1161 is the positive twelfth-difference share. Sealed #1159 is the positive eleventh-difference share. Sealed #1157 is the positive tenth-difference share. Sealed #1155 is the positive ninth-difference share. Sealed #1154 is the positive eighth-difference share. Sealed #1151 is the positive seventh-difference share. Sealed #1150 is the positive fifth-difference share. Sealed #1149 is the positive fourth-difference share. Sealed #1148 is the positive third-difference share. Sealed #1147 is the positive second-difference share. Sealed price jerk is the acceleration of log returns. Held pop is the positive sixth-difference share.
- Level is the rolling mean of that share. Floor 0.50.
- `compute_tvac14_z_level` takes that share and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the binomial probe series, maxdiff 0 on EURUSD and on XAUUSD. Geometry assert GEOM_OK.
- The screened series uses the binomial expansion of the fourteenth difference.
- Modes：Tvac14Fail／Tvac14Clear／Tvac14Both
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud recheck on the sealed wave32 books. H1 resample. The hold did not fire.
- EURUSD H1：n=8295, median ≈0.5000, std ≈0.0303, IQR ≈0.0417, near-median share ≈0.359. Not nearly constant.
- XAUUSD H1：n=8285, median ≈0.5000, std ≈0.0347, IQR ≈0.0463, near-median share ≈0.241. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.

## Neighbor hold
Cloud H1 unsigned level Spearman / sampled pair inversion. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01. Standing inverse is |Spearman| ≥0.995.
- Versus sealed #1163 ≈−0.0213 / 0.5086 and ≈−0.0195 / 0.5068.
- Versus sealed #1161 ≈−0.6558 / 0.7759 and ≈−0.7513 / 0.8138.
- Versus sealed #1159 ≈0.0134 / 0.4949 and ≈−0.0113 / 0.5042.
- Versus sealed #1157 ≈0.4180 / 0.3392 and ≈0.5302 / 0.2986.
- Versus sealed #1155 ≈−0.0651 / 0.5239 and ≈−0.0209 / 0.5068.
- Versus sealed #1154 ≈−0.2190 / 0.5794 and ≈−0.3727 / 0.6360.
- Versus sealed #1151 ≈0.0293 / 0.4883 and ≈0.0045 / 0.4984.
- Versus held pop share ≈0.0583 / 0.4783 and ≈0.2364 / 0.4171.
- Versus sealed #1150 ≈−0.0545 / 0.5193 and ≈0.0275 / 0.4904.
- Versus sealed #1149 ≈−0.0182 / 0.5064 and ≈−0.0431 / 0.5149.
- Versus sealed #1148 ≈−0.0200 / 0.5078 and ≈0.0370 / 0.4877.
- Versus sealed #1147 ≈0.0537 / 0.4806 and ≈0.0194 / 0.4931.
- Versus sealed #1146 ≈−0.0509 / 0.5171 and ≈−0.0089 / 0.5040.
- Versus sealed #1144 ≈−0.0580 / 0.5194 and ≈−0.0193 / 0.5075.
- Versus held expand share ≈0.0050 / 0.4971 and ≈−0.0594 / 0.5202.
- Versus sealed price jerk ≈0.0987 / 0.4642 and ≈−0.0284 / 0.5097.
- Spearman stayed below 0.995 and above −0.995. Pair inversion stayed above 0.01 and below 0.99. The inverse and complement gates do not fire. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- The alternate size form, mean absolute fourteenth difference divided by mean absolute change, stayed below Spearman 0.995 versus every sealed size form. Versus sealed crackle size ≈0.916748 / 0.902322. Versus snap size ≈0.883855 / 0.869778. Versus jerk size ≈0.840818 / 0.829042. Versus accel size ≈0.767239 / 0.757126. Versus held pop size ≈0.939747 / 0.927217. Pop size was never sealed. Versus thirteenth size ≈0.999170 / 0.998914. Thirteenth size was never sealed. Versus twelfth size ≈0.997344 / 0.996531. Twelfth size was never sealed. Versus eleventh size ≈0.993647 / 0.991561. Eleventh size was never sealed. Versus tenth size ≈0.988447 / 0.984745. Tenth size was never sealed. Versus ninth size ≈0.980890 / 0.975095. Ninth size was never sealed. Versus eighth size ≈0.970969 / 0.962709. Eighth size was never sealed. Versus seventh size ≈0.957565 / 0.946849. Seventh size was never sealed. The handed family is the positive fourteenth-difference share.

## 成績
Cloud rerun. This is not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=117 e_is=−0.2111；Clear n_is=19 e_is=−0.1519；Both n_is=117 e_is=−0.1855。XAUUSD H1 Fail n_is=88 e_is=+0.0560；Clear n_is=6 e_is=−0.4435；Both n_is=88 e_is=+0.0560。 XAUUSD Fail and Both have n_is≥50 and e_is>0, so the full 24 was opened. |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_TVAC14HTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘 | proxy ≈**0.0179%/日** `XAUUSD-TVAC14HTF-H1-Tvac14Clear-L24-M2-R48-TS48` n_is=6 e_is=−0.4435 e_oos=+0.4382 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-fifteenth-diff-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_fourteenth_diff_htf_2026_12_12/`  
cloud run log：`research/evidence/_tvac14_prescreen_run.log`  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, pop, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Fifteenth-diff was not opened.  
ZERO_FAMILY_EXHAUSTED does not upgrade claimable.
