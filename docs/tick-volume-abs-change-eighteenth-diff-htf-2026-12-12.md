# tick-volume-abs-change-eighteenth-diff-htf — Track 1 TVAC18

整理時間：2026-12-12 18:27（香港時間 UTC+8）  
Worker：cloud prescreen · Exness M5  
Branch：`cursor/tick-volume-abs-change-eighteenth-diff-htf-3a4a`  
Open tip：handed for the local desk seal  
Screen commit：`03ad412a17df30e4dc1463cf776b2ae2b6d752e1`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1168 TVAC17：local seal PRESCREEN_FAIL 0／6；full 24 stayed closed；accepted head `ecd6504a60a9f488f840168fd84f956bdcef8214`
- Seal SHA `0f1f90e2b061dca6227a639e127409c27121ad31`
- Merge-base of #1168 stayed `620be74e03c0bc7df8cfc8ac54e476a66a4b2960`
- This tip merge-base equals the #1168 head. Git base equals that head.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Seventeenth-diff was not reopened. Sixteenth-diff, fifteenth-diff, fourteenth-diff, thirteenth-diff, twelfth-diff, eleventh-diff, tenth-diff, ninth-diff, eighth-diff, seventh-diff, crackle, snap, jerk, accel, median-time, late-share, trough-lag, peak-lag, and dir-sign-run were not reopened.
- Dir-sign-run stays a held rename of sealed #1135 stay-run. Turn-density stays closed.
- Held tips stay held, including pop, #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- Pop stays held. Its positive sixth-difference share cleared the share gates, but its size form Spearman versus sealed crackle size is ≈0.995665 / 0.995668, at or above 0.995. No pop PR.
- Eighteenth-diff is the positive eighteenth-difference share of absolute tick-volume changes. It is not a rename or rescale of sealed #1168, sealed #1167, sealed #1165, sealed #1164, sealed #1163, sealed #1161, sealed #1159, sealed #1157, sealed #1155, sealed #1154, sealed #1151, sealed #1150, sealed #1149, sealed #1148, sealed #1147, held pop share, held expand share, or sealed price jerk.
- The written size-form hold is versus a sealed size form. The size-form hold versus a sealed size form did not fire. The handed family is the positive eighteenth-difference share.

## 機制
- Live series：sign(window close displacement) × share of look-window absolute tick-volume changes whose eighteenth difference is positive.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Eighteenth-diff is the share of those absolute changes where the change in the seventeenth difference is positive.
- Sealed #1168 is the positive seventeenth-difference share of the same absolute changes. Sealed #1167 is the positive sixteenth-difference share. Sealed #1165 is the positive fifteenth-difference share. Sealed #1164 is the positive fourteenth-difference share. Sealed #1163 is the positive thirteenth-difference share. Sealed #1161 is the positive twelfth-difference share. Sealed #1159 is the positive eleventh-difference share. Sealed #1157 is the positive tenth-difference share. Sealed #1155 is the positive ninth-difference share. Sealed #1154 is the positive eighth-difference share. Sealed #1151 is the positive seventh-difference share. Sealed #1150 is the positive fifth-difference share. Sealed #1149 is the positive fourth-difference share. Sealed #1148 is the positive third-difference share. Sealed #1147 is the positive second-difference share. Sealed price jerk is the acceleration of log returns. Held pop is the positive sixth-difference share.
- Level is the rolling mean of that share. Floor 0.50.
- `compute_tvac18_z_level` takes that share and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the binomial probe series, maxdiff 0 on EURUSD and on XAUUSD. The same level matches the iterated eighteenth difference, maxdiff 0. Geometry assert GEOM_OK.
- The screened series uses the binomial expansion of the eighteenth difference. Compute requires len(vals) >= 20.
- Modes：Tvac18Fail／Tvac18Clear／Tvac18Both
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud probe on the sealed wave32 books. H1 resample min_children=8. The hold did not fire.
- EURUSD H1：n=8295, median 0.5000, std ≈0.0295, IQR ≈0.0333, near-median share ≈0.383. Not nearly constant.
- XAUUSD H1：n=8285, median 0.5000, std ≈0.0330, IQR ≈0.0500, near-median share ≈0.256. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.
- Geometry recheck used H1 resample min_children=4 and finite-level n 8297 and 8294. The local seal will use that local n.

## Neighbor hold
Cloud H1 unsigned level Spearman / sampled pair inversion. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01. Standing inverse is |Spearman| ≥0.995.
- Versus sealed #1168 ≈−0.0167 / 0.5131 and ≈−0.0055 / 0.4992.
- Versus sealed #1167 ≈−0.7452 / 0.8426 and ≈−0.7178 / 0.8056.
- Versus sealed #1165 ≈−0.0021 / 0.4985 and ≈0.0515 / 0.4828.
- Versus sealed #1164 ≈0.5403 / 0.2692 and ≈0.4935 / 0.3033.
- Versus sealed #1163 ≈0.0068 / 0.5034 and ≈−0.0594 / 0.5208.
- Versus sealed #1161 ≈−0.3206 / 0.6298 and ≈−0.2921 / 0.6136.
- Versus sealed #1159 ≈0.0153 / 0.4885 and ≈0.0419 / 0.4861.
- Versus sealed #1157 ≈0.1946 / 0.4254 and ≈0.2022 / 0.4250.
- Versus sealed #1155 ≈0.0239 / 0.4952 and ≈−0.0581 / 0.5206.
- Versus sealed #1154 ≈−0.1178 / 0.5437 and ≈−0.1341 / 0.5493.
- Versus sealed #1151 ≈−0.0058 / 0.4995 and ≈0.0956 / 0.4653.
- Versus held pop share ≈−0.0087 / 0.5037 and ≈0.0825 / 0.4711.
- Versus sealed #1150 ≈0.0228 / 0.4889 and ≈−0.0431 / 0.5151.
- Versus sealed #1149 ≈0.0060 / 0.4976 and ≈0.0203 / 0.4920.
- Versus sealed #1148 ≈−0.0513 / 0.5215 and ≈0.0384 / 0.4870.
- Versus sealed #1147 ≈−0.0103 / 0.5038 and ≈0.0324 / 0.4874.
- Versus sealed #1146 ≈−0.0510 / 0.5205 and ≈−0.0113 / 0.5054.
- Versus sealed #1144 ≈−0.0418 / 0.5170 and ≈−0.0021 / 0.5019.
- Versus held expand share ≈0.0118 / 0.4934 and ≈−0.0675 / 0.5234.
- Versus sealed price jerk ≈0.1127 / 0.4571 and ≈−0.0173 / 0.5066.
- Complements of those named series also stayed inside the same gates.
- Spearman stayed below 0.995 and above −0.995. Pair inversion stayed above 0.01 and below 0.99. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- Size form: mean absolute eighteenth difference divided by mean absolute change, then the rolling mean. Spearman versus every sealed size form stayed below 0.995. Versus sealed accel size ≈0.724288 / 0.698592. Versus sealed jerk size ≈0.797854 / 0.770180. Versus sealed snap size ≈0.841605 / 0.812915. Versus sealed crackle size ≈0.877103 / 0.848559. Versus held pop size ≈0.902651 / 0.877489. Pop size was never sealed. Versus twelfth size ≈0.981970 / 0.976314. Twelfth size was never sealed. Versus thirteenth size ≈0.987940 / 0.984192. Thirteenth size was never sealed. Versus fourteenth size ≈0.992688 / 0.990414. Fourteenth size was never sealed. Versus fifteenth size ≈0.996024 / 0.994781. Fifteenth size was never sealed. Versus sixteenth size ≈0.998369 / 0.997846. Sixteenth size was never sealed. Versus seventeenth size ≈0.999524 / 0.999347. Seventeenth size was never sealed. SIZE_FORM_SEALED_HITS was empty. The handed family is the positive eighteenth-difference share.

## 成績
Cloud screen. Local rerun on DESKTOP-PKSLKH3 is the seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=110 e_is=−0.0433；Clear n_is=19 e_is=−0.5284；Both n_is=112 e_is=−0.0365。XAUUSD H1 Fail n_is=85 e_is=−0.1861；Clear n_is=6 e_is=−0.5495；Both n_is=85 e_is=−0.1861。 No cell has n_is≥50 and e_is>0, so the full 24 stayed closed. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVAC18HTF_PRESCREEN_FAIL` |
| 最佳非過閘 | proxy ≈**0.0569%/日** `XAUUSD-TVAC18HTF-H1-Tvac18Both-L24-M2-R48-TS48` n_is=85 e_is=−0.1861 e_oos=+0.1621 proxy 0.0005688121824534478 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-nineteenth-diff-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_eighteenth_diff_htf_2026_12_12/`  
cloud run log left uncommitted：`research/evidence/_tvac18_prescreen_run.log`  
Bar caches：wave32, force_fetch=false, source `local_npz_cache_force_fetch_false`. Runner evidence rows point at that sealed cache, sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12` and `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, pop, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Nineteenth-diff was not opened.  
PRESCREEN_FAIL does not upgrade claimable.  
Cloud screen finished 2026-12-12 18:27 HKT.  
Screen commit：`03ad412a17df30e4dc1463cf776b2ae2b6d752e1`. The following commit records this SHA.
