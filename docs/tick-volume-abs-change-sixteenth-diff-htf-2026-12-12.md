# tick-volume-abs-change-sixteenth-diff-htf — Track 1 TVAC16

整理時間：2026-12-12 18:09（香港時間 UTC+8）  
Worker：cloud prescreen · Exness M5  
Branch：`cursor/tick-volume-abs-change-sixteenth-diff-htf-3a4a`  
Open tip：handed for the local desk seal  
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
- The sixteenth size form Spearman versus sealed crackle size is ≈0.896075 / 0.874624, below 0.995. Versus sealed snap size ≈0.861577 / 0.840208. Versus sealed jerk size ≈0.817974 / 0.798273. Versus sealed accel size ≈0.744260 / 0.726308. Versus fifteenth size ≈0.999346 / 0.999126. Fifteenth size was never sealed. Versus fourteenth size ≈0.997874 / 0.997237. Fourteenth size was never sealed. Versus thirteenth size ≈0.994875 / 0.993313. Thirteenth size was never sealed. Versus twelfth size ≈0.990730 / 0.987879. Twelfth size was never sealed. Versus eleventh size ≈0.984837 / 0.979938. Eleventh size was never sealed. Versus tenth size ≈0.977428 / 0.970150. Tenth size was never sealed. Versus ninth size ≈0.967700 / 0.957597. Ninth size was never sealed. Versus eighth size ≈0.955752 / 0.942448. Eighth size was never sealed. Versus seventh size ≈0.940310 / 0.923872. Seventh size was never sealed. Versus held pop size ≈0.920595 / 0.901835. Pop size was never sealed. The written size-form hold is versus a sealed size form. The size-form hold versus a sealed size form did not fire. The handed family is the positive sixteenth-difference share.

## 機制
- Live series：sign(window close displacement) × share of look-window absolute tick-volume changes whose sixteenth difference is positive.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Sixteenth-diff is the share of those absolute changes where the change in the fifteenth difference is positive.
- Sealed #1165 is the positive fifteenth-difference share of the same absolute changes. Sealed #1164 is the positive fourteenth-difference share. Sealed #1163 is the positive thirteenth-difference share. Sealed #1161 is the positive twelfth-difference share. Sealed #1159 is the positive eleventh-difference share. Sealed #1157 is the positive tenth-difference share. Sealed #1155 is the positive ninth-difference share. Sealed #1154 is the positive eighth-difference share. Sealed #1151 is the positive seventh-difference share. Sealed #1150 is the positive fifth-difference share. Sealed #1149 is the positive fourth-difference share. Sealed #1148 is the positive third-difference share. Sealed #1147 is the positive second-difference share. Sealed price jerk is the acceleration of log returns. Held pop is the positive sixth-difference share.
- Level is the rolling mean of that share. Floor 0.50.
- `compute_tvac16_z_level` takes that share and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the binomial probe series, maxdiff 0 on EURUSD and on XAUUSD. Geometry assert GEOM_OK.
- The screened series uses the binomial expansion of the sixteenth difference.
- Modes：Tvac16Fail／Tvac16Clear／Tvac16Both
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud recheck on the sealed wave32 books. H1 resample. The hold did not fire.
- EURUSD H1：n=8295, median ≈0.5000, std ≈0.0286, IQR ≈0.0357, near-median share ≈0.318. Not nearly constant.
- XAUUSD H1：n=8285, median ≈0.4940, std ≈0.0333, IQR ≈0.0417, near-median share ≈0.200. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.

## Neighbor hold
Cloud H1 unsigned level Spearman / sampled pair inversion. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01. Standing inverse is |Spearman| ≥0.995.
- Versus sealed #1165 ≈−0.0593 / 0.5220 and ≈−0.0113 / 0.5052.
- Versus sealed #1164 ≈−0.7162 / 0.8169 and ≈−0.7245 / 0.8031.
- Versus sealed #1163 ≈0.0289 / 0.4883 and ≈0.0205 / 0.4914.
- Versus sealed #1161 ≈0.4100 / 0.3300 and ≈0.5176 / 0.2994.
- Versus sealed #1159 ≈−0.0190 / 0.5051 and ≈−0.0114 / 0.5058.
- Versus sealed #1157 ≈−0.2320 / 0.5906 and ≈−0.3584 / 0.6306.
- Versus sealed #1155 ≈0.0168 / 0.4938 and ≈0.0422 / 0.4840.
- Versus sealed #1154 ≈0.0671 / 0.4743 and ≈0.2600 / 0.4058.
- Versus sealed #1151 ≈−0.0301 / 0.5096 and ≈−0.0594 / 0.5223.
- Versus held pop share ≈0.0284 / 0.4910 and ≈−0.1987 / 0.5708.
- Versus sealed #1150 ≈0.0170 / 0.4938 and ≈0.0570 / 0.4797.
- Versus sealed #1149 ≈−0.0264 / 0.5095 and ≈0.0694 / 0.4752.
- Versus sealed #1148 ≈−0.0000 / 0.5008 and ≈−0.0544 / 0.5200.
- Versus sealed #1147 ≈0.0258 / 0.4901 and ≈−0.0042 / 0.5018.
- Versus sealed #1146 ≈0.0930 / 0.4672 and ≈0.0539 / 0.4816.
- Versus sealed #1144 ≈0.0896 / 0.4686 and ≈0.0469 / 0.4841.
- Versus held expand share ≈0.0146 / 0.4937 and ≈0.1164 / 0.4587.
- Versus sealed price jerk ≈−0.0700 / 0.5262 and ≈0.0586 / 0.4796.
- Spearman stayed below 0.995 and above −0.995. Pair inversion stayed above 0.01 and below 0.99. The inverse and complement gates do not fire. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- The alternate size form, mean absolute sixteenth difference divided by mean absolute change, stayed below Spearman 0.995 versus every sealed size form. Versus sealed crackle size ≈0.896075 / 0.874624. Versus snap size ≈0.861577 / 0.840208. Versus jerk size ≈0.817974 / 0.798273. Versus accel size ≈0.744260 / 0.726308. Versus held pop size ≈0.920595 / 0.901835. Pop size was never sealed. Versus fifteenth size ≈0.999346 / 0.999126. Fifteenth size was never sealed. Versus fourteenth size ≈0.997874 / 0.997237. Fourteenth size was never sealed. Versus thirteenth size ≈0.994875 / 0.993313. Thirteenth size was never sealed. Versus twelfth size ≈0.990730 / 0.987879. Twelfth size was never sealed. Versus eleventh size ≈0.984837 / 0.979938. Eleventh size was never sealed. Versus tenth size ≈0.977428 / 0.970150. Tenth size was never sealed. Versus ninth size ≈0.967700 / 0.957597. Ninth size was never sealed. Versus eighth size ≈0.955752 / 0.942448. Eighth size was never sealed. Versus seventh size ≈0.940310 / 0.923872. Seventh size was never sealed. The handed family is the positive sixteenth-difference share.

## 成績
Cloud rerun. This is not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=108 e_is=−0.1831；Clear n_is=17 e_is=−0.4541；Both n_is=109 e_is=−0.1645。XAUUSD H1 Fail n_is=86 e_is=−0.2176；Clear n_is=15 e_is=+0.0498；Both n_is=88 e_is=−0.1894。 No cell has n_is≥50 and e_is>0, so the full 24 stayed closed. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVAC16HTF_PRESCREEN_FAIL` |
| 最佳非過閘 | proxy ≈**0.0158%/日** `XAUUSD-TVAC16HTF-H1-Tvac16Clear-L24-M2-R48-TS48` n_is=15 e_is=+0.0498 e_oos=+0.4505 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-seventeenth-diff-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_sixteenth_diff_htf_2026_12_12/`  
cloud run log：`research/evidence/_tvac16_prescreen_run.log`  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, pop, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Seventeenth-diff was not opened.  
PRESCREEN_FAIL does not upgrade claimable.
