# tick-volume-abs-change-eleventh-diff-htf — Track 1 TVAC11

整理時間：2026-12-12 17:22（香港時間 UTC+8）  
Worker：cloud prescreen · Exness M5  
Branch：`cursor/tick-volume-abs-change-eleventh-diff-htf-3a4a`  
Open tip：handed for the local desk seal  
Screen commit：`86164ccfff8007c4c31e3cdc6766a37b3a8cc432`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1157 TVAC10：local seal ZERO_FAMILY_EXHAUSTED 0／24 after local prescreen 2／6；accepted head `d77a0ce37865e237a728467c07d991974600ef01`
- Seal SHA `c3a1dff7d3e937d5f1840e29bdfb3c8e965f09d4`
- Merge-base of #1157 stayed `e6d0b589c413a5678516c90d2642f94ea3733fb7`
- This tip merge-base equals the #1157 head. Git base equals that head.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Tenth-diff was not reopened. Ninth-diff, eighth-diff, seventh-diff, crackle, snap, jerk, accel, median-time, late-share, trough-lag, peak-lag, and dir-sign-run were not reopened.
- Dir-sign-run stays a held rename of sealed #1135 stay-run. Turn-density stays closed.
- Held tips stay held, including pop, #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- Pop stays held. Its positive sixth-difference share cleared the share gates, but its size form Spearman versus sealed crackle size is ≈0.995665 / 0.995668, at or above 0.995. No pop PR.
- Eleventh-diff is the positive eleventh-difference share of absolute tick-volume changes. It is not a rename or rescale of sealed #1157, sealed #1155, sealed #1154, sealed #1151, sealed #1150, sealed #1149, sealed #1148, sealed #1147, held pop share, held expand share, or sealed price jerk.
- The eleventh size form Spearman versus sealed crackle size is ≈0.948786 / 0.944060, below 0.995. Versus sealed snap size ≈0.920033 / 0.916435. Versus sealed jerk size ≈0.879015 / 0.878579. Versus sealed accel size ≈0.807586 / 0.808689. Versus tenth size ≈0.998824 / 0.998492. Tenth size was never sealed. Versus ninth size ≈0.996102 / 0.995119. Ninth size was never sealed. Versus eighth size ≈0.990413 / 0.988253. Eighth size was never sealed. Versus seventh size ≈0.981595 / 0.978220. Seventh size was never sealed. Versus held pop size ≈0.968149 / 0.963994. Pop size was never sealed. The written size-form hold is versus a sealed size form. The size-form hold versus a sealed size form did not fire. The handed family is the positive eleventh-difference share.

## 機制
- Live series：sign(window close displacement) × share of look-window absolute tick-volume changes whose eleventh difference is positive.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Eleventh-diff is the share of those absolute changes where the change in the tenth difference is positive.
- Sealed #1157 is the positive tenth-difference share of the same absolute changes. Sealed #1155 is the positive ninth-difference share. Sealed #1154 is the positive eighth-difference share. Sealed #1151 is the positive seventh-difference share. Sealed #1150 is the positive fifth-difference share. Sealed #1149 is the positive fourth-difference share. Sealed #1148 is the positive third-difference share. Sealed #1147 is the positive second-difference share. Sealed price jerk is the acceleration of log returns. Held pop is the positive sixth-difference share.
- Level is the rolling mean of that share. Floor 0.50.
- `compute_tvac11_z_level` takes that share and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0. Geometry assert GEOM_OK.
- Modes：Tvac11Fail／Tvac11Clear／Tvac11Both

## Rolling level
Cloud recheck on the sealed wave32 books. H1 resample. The hold did not fire.
- EURUSD H1：n=8295, median ≈0.5000, std ≈0.0320, IQR ≈0.0417, near-median share ≈0.253. Not nearly constant.
- XAUUSD H1：n=8285, median ≈0.5069, std ≈0.0349, IQR ≈0.0486, near-median share ≈0.184. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.

## Neighbor hold
Cloud H1 unsigned level Spearman / sampled pair inversion. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01. Standing inverse is |Spearman| ≥0.995.
- Versus sealed #1157 ≈0.0291 / 0.4891 and ≈0.0269 / 0.4905.
- Versus sealed #1155 ≈−0.6648 / 0.7693 and ≈−0.6449 / 0.7522.
- Versus sealed #1154 ≈−0.0201 / 0.5067 and ≈−0.0395 / 0.5144.
- Versus sealed #1151 ≈0.3909 / 0.3543 and ≈0.4211 / 0.3461.
- Versus held pop share ≈0.0610 / 0.4779 and ≈0.0578 / 0.4797.
- Versus sealed #1150 ≈−0.1646 / 0.5586 and ≈−0.2521 / 0.5893.
- Versus sealed #1149 ≈−0.0738 / 0.5258 and ≈0.0801 / 0.4725.
- Versus sealed #1148 ≈0.0280 / 0.4901 and ≈0.0487 / 0.4832.
- Versus sealed #1147 ≈0.0106 / 0.4958 and ≈−0.1146 / 0.5395.
- Versus sealed #1146 ≈0.0018 / 0.5001 and ≈−0.0361 / 0.5131.
- Versus sealed #1144 ≈0.0061 / 0.4988 and ≈−0.0273 / 0.5098.
- Versus held expand share ≈−0.0134 / 0.5039 and ≈0.0828 / 0.4721.
- Versus sealed price jerk ≈−0.0001 / 0.5002 and ≈−0.0136 / 0.5044.
- Spearman stayed below 0.995 and above −0.995. Pair inversion stayed above 0.01 and below 0.99. The inverse and complement gates do not fire. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- The alternate size form, mean absolute eleventh difference divided by mean absolute change, stayed below Spearman 0.995 versus every sealed size form. Versus sealed crackle size ≈0.948786 / 0.944060. Versus snap size ≈0.920033 / 0.916435. Versus jerk size ≈0.879015 / 0.878579. Versus accel size ≈0.807586 / 0.808689. Versus held pop size ≈0.968149 / 0.963994. Pop size was never sealed. Versus tenth size ≈0.998824 / 0.998492. Tenth size was never sealed. Versus ninth size ≈0.996102 / 0.995119. Ninth size was never sealed. Versus eighth size ≈0.990413 / 0.988253. Eighth size was never sealed. Versus seventh size ≈0.981595 / 0.978220. Seventh size was never sealed. The handed family is the positive eleventh-difference share.

## 成績
Cloud rerun. This is not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=104 e_is=−0.1329；Clear n_is=21 e_is=−0.4709；Both n_is=105 e_is=−0.2250。XAUUSD H1 Fail n_is=107 e_is=−0.0704；Clear n_is=20 e_is=+0.3244；Both n_is=108 e_is=−0.0028。 No cell has n_is≥50 and e_is>0. XAUUSD Clear has e_is>0 but n_is=20. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVAC11HTF_PRESCREEN_FAIL` |
| 最佳非過閘 | proxy ≈**0.0412%/日** `XAUUSD-TVAC11HTF-H1-Tvac11Both-L24-M2-R48-TS48` n_is=108 e_is=−0.0028 e_oos=+0.1176 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-twelfth-diff-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_eleventh_diff_htf_2026_12_12/`  
cloud run log：`research/evidence/_tvac11_prescreen_run.log`  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, pop, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Twelfth-diff was not opened.  
PRESCREEN_FAIL does not upgrade claimable.
