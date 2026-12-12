# tick-volume-abs-change-thirteenth-diff-htf — Track 1 TVAC13

整理時間：2026-12-12 17:43（香港時間 UTC+8）  
Worker：cloud prescreen · Exness M5  
Branch：`cursor/tick-volume-abs-change-thirteenth-diff-htf-3a4a`  
Open tip：handed for the local desk seal  
Screen commit：`62d67f436c32b75e6635bbb28f6abff79d29569b`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1161 TVAC12：local seal ZERO_FAMILY_EXHAUSTED 0／24 after local prescreen 1／6；accepted head `eb909cde1fab322e7d0cb142fdcbdb2e6790860c`
- Seal SHA `043daad4ba13e927923fb02f167b4623a3c03d16`
- Merge-base of #1161 stayed `229c58279f5199e8679d922791d434da2d07b811`
- This tip merge-base equals the #1161 head. Git base equals that head.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Twelfth-diff was not reopened. Eleventh-diff, tenth-diff, ninth-diff, eighth-diff, seventh-diff, crackle, snap, jerk, accel, median-time, late-share, trough-lag, peak-lag, and dir-sign-run were not reopened.
- Dir-sign-run stays a held rename of sealed #1135 stay-run. Turn-density stays closed.
- Held tips stay held, including pop, #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- Pop stays held. Its positive sixth-difference share cleared the share gates, but its size form Spearman versus sealed crackle size is ≈0.995665 / 0.995668, at or above 0.995. No pop PR.
- Thirteenth-diff is the positive thirteenth-difference share of absolute tick-volume changes. It is not a rename or rescale of sealed #1161, sealed #1159, sealed #1157, sealed #1155, sealed #1154, sealed #1151, sealed #1150, sealed #1149, sealed #1148, sealed #1147, held pop share, held expand share, or sealed price jerk.
- The thirteenth size form Spearman versus sealed crackle size is ≈0.927174 / 0.915906, below 0.995. Versus sealed snap size ≈0.895402 / 0.884849. Versus sealed jerk size ≈0.852738 / 0.844431. Versus sealed accel size ≈0.779698 / 0.772992. Versus twelfth size ≈0.999073 / 0.998785. Twelfth size was never sealed. Versus eleventh size ≈0.997021 / 0.996028. Eleventh size was never sealed. Versus tenth size ≈0.992853 / 0.990578. Tenth size was never sealed. Versus ninth size ≈0.986809 / 0.982868. Ninth size was never sealed. Versus eighth size ≈0.978037 / 0.972033. Eighth size was never sealed. Versus seventh size ≈0.965941 / 0.957730. Seventh size was never sealed. Versus held pop size ≈0.949305 / 0.939686. Pop size was never sealed. The written size-form hold is versus a sealed size form. The size-form hold versus a sealed size form did not fire. The handed family is the positive thirteenth-difference share.

## 機制
- Live series：sign(window close displacement) × share of look-window absolute tick-volume changes whose thirteenth difference is positive.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Thirteenth-diff is the share of those absolute changes where the change in the twelfth difference is positive.
- Sealed #1161 is the positive twelfth-difference share of the same absolute changes. Sealed #1159 is the positive eleventh-difference share. Sealed #1157 is the positive tenth-difference share. Sealed #1155 is the positive ninth-difference share. Sealed #1154 is the positive eighth-difference share. Sealed #1151 is the positive seventh-difference share. Sealed #1150 is the positive fifth-difference share. Sealed #1149 is the positive fourth-difference share. Sealed #1148 is the positive third-difference share. Sealed #1147 is the positive second-difference share. Sealed price jerk is the acceleration of log returns. Held pop is the positive sixth-difference share.
- Level is the rolling mean of that share. Floor 0.50.
- `compute_tvac13_z_level` takes that share and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the binomial probe series, maxdiff 0 on EURUSD and on XAUUSD. Geometry assert GEOM_OK.
- The screened series uses the binomial expansion of the thirteenth difference.
- Modes：Tvac13Fail／Tvac13Clear／Tvac13Both
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud recheck on the sealed wave32 books. H1 resample. The hold did not fire.
- EURUSD H1：n=8295, median ≈0.5000, std ≈0.0306, IQR ≈0.0375, near-median share ≈0.322. Not nearly constant.
- XAUUSD H1：n=8285, median ≈0.5000, std ≈0.0344, IQR ≈0.0458, near-median share ≈0.217. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.

## Neighbor hold
Cloud H1 unsigned level Spearman / sampled pair inversion. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01. Standing inverse is |Spearman| ≥0.995.
- Versus sealed #1161 ≈0.0598 / 0.4778 and ≈0.0460 / 0.4837.
- Versus sealed #1159 ≈−0.6758 / 0.7830 and ≈−0.7326 / 0.8027.
- Versus sealed #1157 ≈−0.0323 / 0.5120 and ≈−0.0275 / 0.5093.
- Versus sealed #1155 ≈0.4646 / 0.3222 and ≈0.4688 / 0.3245.
- Versus sealed #1154 ≈−0.0302 / 0.5112 and ≈0.0646 / 0.4769.
- Versus sealed #1151 ≈−0.2868 / 0.6057 and ≈−0.3109 / 0.6119.
- Versus held pop share ≈−0.0151 / 0.5050 and ≈−0.0548 / 0.5193.
- Versus sealed #1150 ≈0.1096 / 0.4612 and ≈0.1767 / 0.4385.
- Versus sealed #1149 ≈0.0790 / 0.4739 and ≈−0.0799 / 0.5275.
- Versus sealed #1148 ≈−0.0073 / 0.5029 and ≈−0.0592 / 0.5207.
- Versus sealed #1147 ≈−0.0447 / 0.5152 and ≈0.0737 / 0.4744.
- Versus sealed #1146 ≈0.0137 / 0.4956 and ≈0.0259 / 0.4915.
- Versus sealed #1144 ≈0.0110 / 0.4965 and ≈0.0165 / 0.4947.
- Versus held expand share ≈0.0342 / 0.4881 and ≈−0.0523 / 0.5179.
- Versus sealed price jerk ≈0.0170 / 0.4938 and ≈0.0455 / 0.4847.
- Spearman stayed below 0.995 and above −0.995. Pair inversion stayed above 0.01 and below 0.99. The inverse and complement gates do not fire. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- The alternate size form, mean absolute thirteenth difference divided by mean absolute change, stayed below Spearman 0.995 versus every sealed size form. Versus sealed crackle size ≈0.927174 / 0.915906. Versus snap size ≈0.895402 / 0.884849. Versus jerk size ≈0.852738 / 0.844431. Versus accel size ≈0.779698 / 0.772992. Versus held pop size ≈0.949305 / 0.939686. Pop size was never sealed. Versus twelfth size ≈0.999073 / 0.998785. Twelfth size was never sealed. Versus eleventh size ≈0.997021 / 0.996028. Eleventh size was never sealed. Versus tenth size ≈0.992853 / 0.990578. Tenth size was never sealed. Versus ninth size ≈0.986809 / 0.982868. Ninth size was never sealed. Versus eighth size ≈0.978037 / 0.972033. Eighth size was never sealed. Versus seventh size ≈0.965941 / 0.957730. Seventh size was never sealed. The handed family is the positive thirteenth-difference share.

## 成績
Cloud rerun. This is not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=112 e_is=−0.1319；Clear n_is=19 e_is=+0.0332；Both n_is=112 e_is=−0.1319。XAUUSD H1 Fail n_is=92 e_is=−0.2584；Clear n_is=12 e_is=−0.0167；Both n_is=93 e_is=−0.2898。 No cell has n_is≥50 and e_is>0. EURUSD Clear has e_is>0 but n_is=19. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVAC13HTF_PRESCREEN_FAIL` |
| 最佳非過閘 | proxy ≈**0.0400%/日** `XAUUSD-TVAC13HTF-H1-Tvac13Clear-L24-M2-R48-TS48` n_is=12 e_is=−0.0167 e_oos=+0.7603 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-fourteenth-diff-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_thirteenth_diff_htf_2026_12_12/`  
cloud run log：`research/evidence/_tvac13_prescreen_run.log`  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, pop, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Fourteenth-diff was not opened.  
PRESCREEN_FAIL does not upgrade claimable.
