# tick-volume-abs-change-seventeenth-diff-htf — Track 1 TVAC17

整理時間：2026-12-12 18:17（香港時間 UTC+8）  
Worker：cloud prescreen · Exness M5  
Branch：`cursor/tick-volume-abs-change-seventeenth-diff-htf-3a4a`  
Open tip：handed for the local desk seal  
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
- The seventeenth size form Spearman versus sealed crackle size is ≈0.885986 / 0.860746, below 0.995. Versus sealed snap size ≈0.850946 / 0.825838. Versus sealed jerk size ≈0.807293 / 0.783107. Versus sealed accel size ≈0.733610 / 0.711634. Versus sixteenth size ≈0.999403 / 0.999184. Sixteenth size was never sealed. Versus fifteenth size ≈0.998089 / 0.997514. Fifteenth size was never sealed. Versus fourteenth size ≈0.995375 / 0.993942. Fourteenth size was never sealed. Versus thirteenth size ≈0.991616 / 0.989049. Thirteenth size was never sealed. Versus twelfth size ≈0.986305 / 0.982076. Twelfth size was never sealed. Versus eleventh size ≈0.979594 / 0.972968. Eleventh size was never sealed. Versus tenth size ≈0.971148 / 0.961857. Tenth size was never sealed. Versus ninth size ≈0.960593 / 0.948059. Ninth size was never sealed. Versus eighth size ≈0.947796 / 0.931800. Eighth size was never sealed. Versus seventh size ≈0.931528 / 0.912007. Seventh size was never sealed. Versus held pop size ≈0.911105 / 0.889067. Pop size was never sealed. The written size-form hold is versus a sealed size form. The size-form hold versus a sealed size form did not fire. The handed family is the positive seventeenth-difference share.

## 機制
- Live series：sign(window close displacement) × share of look-window absolute tick-volume changes whose seventeenth difference is positive.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Seventeenth-diff is the share of those absolute changes where the change in the sixteenth difference is positive.
- Sealed #1167 is the positive sixteenth-difference share of the same absolute changes. Sealed #1165 is the positive fifteenth-difference share. Sealed #1164 is the positive fourteenth-difference share. Sealed #1163 is the positive thirteenth-difference share. Sealed #1161 is the positive twelfth-difference share. Sealed #1159 is the positive eleventh-difference share. Sealed #1157 is the positive tenth-difference share. Sealed #1155 is the positive ninth-difference share. Sealed #1154 is the positive eighth-difference share. Sealed #1151 is the positive seventh-difference share. Sealed #1150 is the positive fifth-difference share. Sealed #1149 is the positive fourth-difference share. Sealed #1148 is the positive third-difference share. Sealed #1147 is the positive second-difference share. Sealed price jerk is the acceleration of log returns. Held pop is the positive sixth-difference share.
- Level is the rolling mean of that share. Floor 0.50.
- `compute_tvac17_z_level` takes that share and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the binomial probe series, maxdiff 0 on EURUSD and on XAUUSD. Geometry assert GEOM_OK.
- The screened series uses the binomial expansion of the seventeenth difference. Compute requires len(vals) >= 19.
- Modes：Tvac17Fail／Tvac17Clear／Tvac17Both
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud recheck on the sealed wave32 books. H1 resample. The hold did not fire.
- EURUSD H1：n=8295, median ≈0.5000, std ≈0.0298, IQR ≈0.0417, near-median share ≈0.333. Not nearly constant.
- XAUUSD H1：n=8285, median ≈0.5000, std ≈0.0325, IQR ≈0.0417, near-median share ≈0.231. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.

## Neighbor hold
Cloud H1 unsigned level Spearman / sampled pair inversion. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01. Standing inverse is |Spearman| ≥0.995.
- Versus sealed #1167 ≈0.0877 / 0.4659 and ≈0.0115 / 0.4952.
- Versus sealed #1165 ≈−0.7024 / 0.8126 and ≈−0.7332 / 0.8227.
- Versus sealed #1164 ≈−0.0887 / 0.5337 and ≈−0.0135 / 0.5046.
- Versus sealed #1163 ≈0.4875 / 0.3021 and ≈0.5261 / 0.2901.
- Versus sealed #1161 ≈0.0593 / 0.4777 and ≈0.0217 / 0.4910.
- Versus sealed #1159 ≈−0.3014 / 0.6206 and ≈−0.3617 / 0.6397.
- Versus sealed #1157 ≈−0.0337 / 0.5140 and ≈−0.0212 / 0.5076.
- Versus sealed #1155 ≈0.2040 / 0.4231 and ≈0.1694 / 0.4346.
- Versus sealed #1154 ≈−0.0303 / 0.5130 and ≈0.0464 / 0.4836.
- Versus sealed #1151 ≈−0.1718 / 0.5648 and ≈−0.1441 / 0.5546.
- Versus held pop share ≈0.0181 / 0.4928 and ≈−0.0204 / 0.5067.
- Versus sealed #1150 ≈0.0402 / 0.4849 and ≈0.1481 / 0.4458.
- Versus sealed #1149 ≈0.0553 / 0.4822 and ≈−0.0325 / 0.5115.
- Versus sealed #1148 ≈0.0344 / 0.4870 and ≈−0.0280 / 0.5096.
- Versus sealed #1147 ≈0.0353 / 0.4894 and ≈−0.0491 / 0.5165.
- Versus sealed #1146 ≈0.0307 / 0.4890 and ≈−0.0101 / 0.5040.
- Versus sealed #1144 ≈0.0263 / 0.4908 and ≈−0.0039 / 0.5017.
- Versus held expand share ≈0.0097 / 0.4974 and ≈−0.0232 / 0.5079.
- Versus sealed price jerk ≈−0.0468 / 0.5170 and ≈0.0547 / 0.4784.
- Spearman stayed below 0.995 and above −0.995. Pair inversion stayed above 0.01 and below 0.99. The inverse and complement gates do not fire. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- The alternate size form, mean absolute seventeenth difference divided by mean absolute change, stayed below Spearman 0.995 versus every sealed size form. Versus sealed crackle size ≈0.885986 / 0.860746. Versus snap size ≈0.850946 / 0.825838. Versus jerk size ≈0.807293 / 0.783107. Versus accel size ≈0.733610 / 0.711634. Versus held pop size ≈0.911105 / 0.889067. Pop size was never sealed. Versus sixteenth size ≈0.999403 / 0.999184. Sixteenth size was never sealed. Versus fifteenth size ≈0.998089 / 0.997514. Fifteenth size was never sealed. Versus fourteenth size ≈0.995375 / 0.993942. Fourteenth size was never sealed. Versus thirteenth size ≈0.991616 / 0.989049. Thirteenth size was never sealed. Versus twelfth size ≈0.986305 / 0.982076. Twelfth size was never sealed. Versus eleventh size ≈0.979594 / 0.972968. Eleventh size was never sealed. Versus tenth size ≈0.971148 / 0.961857. Tenth size was never sealed. Versus ninth size ≈0.960593 / 0.948059. Ninth size was never sealed. Versus eighth size ≈0.947796 / 0.931800. Eighth size was never sealed. Versus seventh size ≈0.931528 / 0.912007. Seventh size was never sealed. The handed family is the positive seventeenth-difference share.

## 成績
Cloud rerun. This is not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=111 e_is=−0.2715；Clear n_is=17 e_is=−0.3376；Both n_is=111 e_is=−0.2445。XAUUSD H1 Fail n_is=90 e_is=−0.3158；Clear n_is=11 e_is=−0.4463；Both n_is=90 e_is=−0.3158。 No cell has n_is≥50 and e_is>0, so the full 24 stayed closed. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVAC17HTF_PRESCREEN_FAIL` |
| 最佳非過閘 | proxy ≈**0.0603%/日** `XAUUSD-TVAC17HTF-H1-Tvac17Clear-L24-M2-R48-TS48` n_is=11 e_is=−0.4463 e_oos=+1.7182 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-eighteenth-diff-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_seventeenth_diff_htf_2026_12_12/`  
cloud run log：`research/evidence/_tvac17_prescreen_run.log`  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, pop, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Eighteenth-diff was not opened.  
PRESCREEN_FAIL does not upgrade claimable.
