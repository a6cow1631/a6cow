# tick-volume-abs-change-fifteenth-diff-htf — Track 1 TVAC15

整理時間：2026-12-12 17:59（香港時間 UTC+8）  
Worker：cloud prescreen · Exness M5  
Branch：`cursor/tick-volume-abs-change-fifteenth-diff-htf-3a4a`  
Open tip：handed for the local desk seal  
Screen commit：`d3cbe8cb77fea25981ef23448c47e99615db914c`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud ZERO_FAMILY_EXHAUSTED is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1164 TVAC14：local seal ZERO_FAMILY_EXHAUSTED 0／24 after local prescreen 2／6；accepted head `30811ef9b273064fc03037fd94b478155f4bd80a`
- Seal SHA `abbe33491b71ff0835b6772138d0d549730eb00b`
- Merge-base of #1164 stayed `9e0a263160a78a1f50bea1a6eb478471ae20652b`
- This tip merge-base equals the #1164 head. Git base equals that head.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Fourteenth-diff was not reopened. Thirteenth-diff, twelfth-diff, eleventh-diff, tenth-diff, ninth-diff, eighth-diff, seventh-diff, crackle, snap, jerk, accel, median-time, late-share, trough-lag, peak-lag, and dir-sign-run were not reopened.
- Dir-sign-run stays a held rename of sealed #1135 stay-run. Turn-density stays closed.
- Held tips stay held, including pop, #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- Pop stays held. Its positive sixth-difference share cleared the share gates, but its size form Spearman versus sealed crackle size is ≈0.995665 / 0.995668, at or above 0.995. No pop PR.
- Fifteenth-diff is the positive fifteenth-difference share of absolute tick-volume changes. It is not a rename or rescale of sealed #1164, sealed #1163, sealed #1161, sealed #1159, sealed #1157, sealed #1155, sealed #1154, sealed #1151, sealed #1150, sealed #1149, sealed #1148, sealed #1147, held pop share, held expand share, or sealed price jerk.
- The fifteenth size form Spearman versus sealed crackle size is ≈0.906007 / 0.887723, below 0.995. Versus sealed snap size ≈0.872254 / 0.854338. Versus sealed jerk size ≈0.828850 / 0.812374. Versus sealed accel size ≈0.755213 / 0.740566. Versus fourteenth size ≈0.999242 / 0.998996. Fourteenth size was never sealed. Versus thirteenth size ≈0.997601 / 0.996865. Thirteenth size was never sealed. Versus twelfth size ≈0.994251 / 0.992477. Twelfth size was never sealed. Versus eleventh size ≈0.989597 / 0.986197. Eleventh size was never sealed. Versus tenth size ≈0.983019 / 0.977588. Tenth size was never sealed. Versus ninth size ≈0.974403 / 0.966433. Ninth size was never sealed. Versus eighth size ≈0.963295 / 0.952529. Eighth size was never sealed. Versus seventh size ≈0.948806 / 0.935054. Seventh size was never sealed. Versus held pop size ≈0.929913 / 0.914179. Pop size was never sealed. The written size-form hold is versus a sealed size form. The size-form hold versus a sealed size form did not fire. The handed family is the positive fifteenth-difference share.

## 機制
- Live series：sign(window close displacement) × share of look-window absolute tick-volume changes whose fifteenth difference is positive.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Fifteenth-diff is the share of those absolute changes where the change in the fourteenth difference is positive.
- Sealed #1164 is the positive fourteenth-difference share of the same absolute changes. Sealed #1163 is the positive thirteenth-difference share. Sealed #1161 is the positive twelfth-difference share. Sealed #1159 is the positive eleventh-difference share. Sealed #1157 is the positive tenth-difference share. Sealed #1155 is the positive ninth-difference share. Sealed #1154 is the positive eighth-difference share. Sealed #1151 is the positive seventh-difference share. Sealed #1150 is the positive fifth-difference share. Sealed #1149 is the positive fourth-difference share. Sealed #1148 is the positive third-difference share. Sealed #1147 is the positive second-difference share. Sealed price jerk is the acceleration of log returns. Held pop is the positive sixth-difference share.
- Level is the rolling mean of that share. Floor 0.50.
- `compute_tvac15_z_level` takes that share and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the binomial probe series, maxdiff 0 on EURUSD and on XAUUSD. Geometry assert GEOM_OK.
- The screened series uses the binomial expansion of the fifteenth difference.
- Modes：Tvac15Fail／Tvac15Clear／Tvac15Both
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud recheck on the sealed wave32 books. H1 resample. The hold did not fire.
- EURUSD H1：n=8295, median ≈0.5000, std ≈0.0296, IQR ≈0.0417, near-median share ≈0.265. Not nearly constant.
- XAUUSD H1：n=8285, median ≈0.5000, std ≈0.0339, IQR ≈0.0417, near-median share ≈0.163. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.

## Neighbor hold
Cloud H1 unsigned level Spearman / sampled pair inversion. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01. Standing inverse is |Spearman| ≥0.995.
- Versus sealed #1164 ≈0.0785 / 0.4715 and ≈0.0450 / 0.4840.
- Versus sealed #1163 ≈−0.7377 / 0.8220 and ≈−0.7261 / 0.8044.
- Versus sealed #1161 ≈−0.0726 / 0.5267 and ≈−0.0948 / 0.5338.
- Versus sealed #1159 ≈0.4797 / 0.3062 and ≈0.5459 / 0.2844.
- Versus sealed #1157 ≈0.0072 / 0.4972 and ≈0.0530 / 0.4814.
- Versus sealed #1155 ≈−0.3315 / 0.6261 and ≈−0.2906 / 0.6074.
- Versus sealed #1154 ≈0.0475 / 0.4806 and ≈−0.0744 / 0.5267.
- Versus sealed #1151 ≈0.2410 / 0.4093 and ≈0.2105 / 0.4241.
- Versus held pop share ≈−0.0361 / 0.5132 and ≈0.0423 / 0.4846.
- Versus sealed #1150 ≈−0.1043 / 0.5391 and ≈−0.1525 / 0.5542.
- Versus sealed #1149 ≈−0.0302 / 0.5117 and ≈0.0511 / 0.4817.
- Versus sealed #1148 ≈−0.0048 / 0.5020 and ≈0.0161 / 0.4946.
- Versus sealed #1147 ≈0.0302 / 0.4878 and ≈−0.0175 / 0.5060.
- Versus sealed #1146 ≈−0.0112 / 0.5043 and ≈0.0207 / 0.4929.
- Versus sealed #1144 ≈−0.0117 / 0.5046 and ≈0.0228 / 0.4921.
- Versus held expand share ≈−0.0398 / 0.5152 and ≈0.0641 / 0.4776.
- Versus sealed price jerk ≈0.0388 / 0.4854 and ≈−0.0181 / 0.5064.
- Spearman stayed below 0.995 and above −0.995. Pair inversion stayed above 0.01 and below 0.99. The inverse and complement gates do not fire. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- The alternate size form, mean absolute fifteenth difference divided by mean absolute change, stayed below Spearman 0.995 versus every sealed size form. Versus sealed crackle size ≈0.906007 / 0.887723. Versus snap size ≈0.872254 / 0.854338. Versus jerk size ≈0.828850 / 0.812374. Versus accel size ≈0.755213 / 0.740566. Versus held pop size ≈0.929913 / 0.914179. Pop size was never sealed. Versus fourteenth size ≈0.999242 / 0.998996. Fourteenth size was never sealed. Versus thirteenth size ≈0.997601 / 0.996865. Thirteenth size was never sealed. Versus twelfth size ≈0.994251 / 0.992477. Twelfth size was never sealed. Versus eleventh size ≈0.989597 / 0.986197. Eleventh size was never sealed. Versus tenth size ≈0.983019 / 0.977588. Tenth size was never sealed. Versus ninth size ≈0.974403 / 0.966433. Ninth size was never sealed. Versus eighth size ≈0.963295 / 0.952529. Eighth size was never sealed. Versus seventh size ≈0.948806 / 0.935054. Seventh size was never sealed. The handed family is the positive fifteenth-difference share.

## 成績
Cloud rerun. This is not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=115 e_is=−0.0990；Clear n_is=20 e_is=−0.5600；Both n_is=115 e_is=−0.1251。XAUUSD H1 Fail n_is=102 e_is=+0.0365；Clear n_is=13 e_is=−0.1107；Both n_is=102 e_is=+0.0954。 XAUUSD Fail and Both have n_is≥50 and e_is>0, so the full 24 was opened. |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_TVAC15HTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘 | proxy ≈**0.0415%/日** `GBPUSD-TVAC15HTF-H1-Tvac15Both-L24-M2-R48-TS48` n_is=107 e_is=−0.2936 e_oos=+0.1129 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-sixteenth-diff-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_fifteenth_diff_htf_2026_12_12/`  
cloud run log：`research/evidence/_tvac15_prescreen_run.log`  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, pop, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Sixteenth-diff was not opened.  
ZERO_FAMILY_EXHAUSTED does not upgrade claimable.
