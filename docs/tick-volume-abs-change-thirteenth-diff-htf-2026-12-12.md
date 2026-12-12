# tick-volume-abs-change-thirteenth-diff-htf — Track 1 TVAC13

整理時間：2026-12-12 17:47（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-thirteenth-diff-htf-3a4a`  
Local seal：PRESCREEN_FAIL 0／6. Full 24 stayed closed.  
Screen commit：`62d67f436c32b75e6635bbb28f6abff79d29569b`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1161 TVAC12：local seal ZERO_FAMILY_EXHAUSTED 0／24 after local prescreen 1／6；accepted head `eb909cde1fab322e7d0cb142fdcbdb2e6790860c`
- Seal SHA `043daad4ba13e927923fb02f167b4623a3c03d16`
- Merge-base of #1161 stayed `229c58279f5199e8679d922791d434da2d07b811`
- This tip merge-base equals the #1161 head. Git base equals that head.
- #1162 local seal stays accepted. That seal was not reopened.
- GitHub stack：attached above #1161, position 36 of 36. Stack object number 1120.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Twelfth-diff was not reopened. Eleventh-diff, tenth-diff, ninth-diff, eighth-diff, seventh-diff, crackle, snap, jerk, accel, median-time, late-share, trough-lag, peak-lag, and dir-sign-run were not reopened.
- Dir-sign-run stays a held rename of sealed #1135 stay-run. Turn-density stays closed.
- Held tips stay held, including pop, #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- Pop stays held. Its positive sixth-difference share cleared the share gates, but its size form Spearman versus sealed crackle size is at or above 0.995. No pop PR.
- Thirteenth-diff is the positive thirteenth-difference share of absolute tick-volume changes. It is not a rename or rescale of sealed #1161, sealed #1159, sealed #1157, sealed #1155, sealed #1154, sealed #1151, sealed #1150, sealed #1149, sealed #1148, sealed #1147, held pop share, held expand share, or sealed price jerk.
- The thirteenth size form Spearman versus sealed crackle size is ≈0.927551 / 0.915841, below 0.995. Versus sealed snap size ≈0.895788 / 0.884702. Versus sealed jerk size ≈0.853248 / 0.843906. Versus sealed accel size ≈0.780144 / 0.771834. Versus twelfth size ≈0.999077 / 0.998792. Twelfth size was never sealed. Versus eleventh size ≈0.997041 / 0.996062. Eleventh size was never sealed. Versus tenth size ≈0.992904 / 0.990627. Tenth size was never sealed. Versus ninth size ≈0.986900 / 0.982944. Ninth size was never sealed. Versus eighth size ≈0.978174 / 0.972103. Eighth size was never sealed. Versus seventh size ≈0.966135 / 0.957809. Seventh size was never sealed. Versus held pop size ≈0.949577 / 0.939667. Pop size was never sealed. The written size-form hold is versus a sealed size form. The size-form hold versus a sealed size form did not fire. The handed family is the positive thirteenth-difference share.

## 機制
- Live series：sign(window close displacement) × share of look-window absolute tick-volume changes whose thirteenth difference is positive.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Thirteenth-diff is the share of those absolute changes where the change in the twelfth difference is positive.
- Sealed #1161 is the positive twelfth-difference share of the same absolute changes. Sealed #1159 is the positive eleventh-difference share. Sealed #1157 is the positive tenth-difference share. Sealed #1155 is the positive ninth-difference share. Sealed #1154 is the positive eighth-difference share. Sealed #1151 is the positive seventh-difference share. Sealed #1150 is the positive fifth-difference share. Sealed #1149 is the positive fourth-difference share. Sealed #1148 is the positive third-difference share. Sealed #1147 is the positive second-difference share. Sealed price jerk is the acceleration of log returns. Held pop is the positive sixth-difference share.
- Level is the rolling mean of that share. Floor 0.50.
- `compute_tvac13_z_level` takes that share and signs it by the window close displacement. The strategy calls `compute_tvac13_z_level(bars, look)`.
- Generated level matches the binomial probe and the iterated thirteenth-difference probe, maxdiff 0 on EURUSD and on XAUUSD. Geometry assert GEOM_OK.
- The screened series uses the binomial expansion of the thirteenth difference.
- Modes：Tvac13Fail／Tvac13Clear／Tvac13Both
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Local recheck on the sealed wave32 books. H1 resample min_children=4. The hold did not fire.
- EURUSD H1：n=8297, median 0.5000, std ≈0.0306, IQR ≈0.0375, near-median share ≈0.323. Not nearly constant.
- XAUUSD H1：n=8294, median 0.5000, std ≈0.0347, IQR ≈0.0458, near-median share ≈0.215. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.
- Cloud probe n was 8295 and 8285. Local n is the seal figure.

## Neighbor hold
Local H1 unsigned level Spearman / sampled pair inversion, seed 1163. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01. Standing inverse is |Spearman| ≥0.995. Higher-diff sealed levels matched the iterated-difference series, maxdiff 0, before the XAUUSD neighbor reprint.
- Versus sealed #1161 ≈0.0585 / 0.4776 and ≈0.0356 / 0.4909.
- Versus sealed #1159 ≈−0.6746 / 0.7792 and ≈−0.7364 / 0.8055.
- Versus sealed #1157 ≈−0.0299 / 0.5148 and ≈−0.0239 / 0.5059.
- Versus sealed #1155 ≈0.4631 / 0.3173 and ≈0.4679 / 0.3233.
- Versus sealed #1154 ≈−0.0307 / 0.5120 and ≈0.0565 / 0.4849.
- Versus sealed #1151 ≈−0.2875 / 0.6047 and ≈−0.3143 / 0.6135.
- Versus held pop share ≈−0.0134 / 0.5065 and ≈−0.0458 / 0.5148.
- Versus sealed #1150 ≈0.1130 / 0.4586 and ≈0.1771 / 0.4356.
- Versus sealed #1149 ≈0.0724 / 0.4779 and ≈−0.0781 / 0.5266.
- Versus sealed #1148 ≈−0.0080 / 0.5011 and ≈−0.0608 / 0.5264.
- Versus sealed #1147 ≈−0.0409 / 0.5131 and ≈0.0776 / 0.4758.
- Versus sealed #1146 ≈0.0150 / 0.4948 and ≈0.0173 / 0.4907.
- Versus sealed #1144 ≈0.0127 / 0.4922 and ≈0.0079 / 0.4946.
- Versus held expand share ≈0.0330 / 0.4867 and ≈−0.0496 / 0.5205.
- Versus sealed price jerk ≈0.0210 / 0.4953 and ≈0.0443 / 0.4804.
- Complements of those named series also stayed inside the same gates.
- Spearman stayed below 0.995 and above −0.995. Pair inversion stayed above 0.01 and below 0.99. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- Size form recomputed locally: mean absolute thirteenth difference divided by mean absolute change, then the rolling mean. Spearman versus every sealed size form stayed below 0.995. Versus sealed accel size ≈0.780144 / 0.771834. Versus sealed jerk size ≈0.853248 / 0.843906. Versus sealed snap size ≈0.895788 / 0.884702. Versus sealed crackle size ≈0.927551 / 0.915841. Versus held pop size ≈0.949577 / 0.939667. Pop size was never sealed. Versus seventh size ≈0.966135 / 0.957809. Seventh size was never sealed. Versus eighth size ≈0.978174 / 0.972103. Eighth size was never sealed. Versus ninth size ≈0.986900 / 0.982944. Ninth size was never sealed. Versus tenth size ≈0.992904 / 0.990627. Tenth size was never sealed. Versus eleventh size ≈0.997041 / 0.996062. Eleventh size was never sealed. Versus twelfth size ≈0.999077 / 0.998792. Twelfth size was never sealed. SIZE_FORM_SEALED_HITS was empty. The handed family is the positive thirteenth-difference share.

## 成績
Local rerun. Cloud PRESCREEN_FAIL is not this seal. Local gate figures match the cloud screen. Cloud is still not the seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=112 e_is=−0.1319；Clear n_is=19 e_is=+0.0332；Both n_is=112 e_is=−0.1319。XAUUSD H1 Fail n_is=92 e_is=−0.2584；Clear n_is=12 e_is=−0.0167；Both n_is=93 e_is=−0.2898。 No cell has n_is≥50 and e_is>0. EURUSD Clear has e_is>0 but n_is=19. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVAC13HTF_PRESCREEN_FAIL` |
| 最佳非過閘 | proxy ≈**0.0400%/日** `XAUUSD-TVAC13HTF-H1-Tvac13Clear-L24-M2-R48-TS48` n_is=12 e_is=−0.0167 e_oos=+0.7603 proxy 0.00040009692789399765 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-fourteenth-diff-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_thirteenth_diff_htf_2026_12_12/`  
local run log：`research/evidence/_tvac13_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false, source `local_npz_cache_force_fetch_false`. Sealed books `EURUSD_M5_6c37ad6319af.npz` and `XAUUSD_M5_d9213a8896ae.npz`. Runner evidence rows point at that sealed cache through the local junction, sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12` and `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, pop, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Fourteenth-diff was not opened.  
PRESCREEN_FAIL does not upgrade claimable.  
Local seal finished 2026-12-12 17:47 HKT.  
Seal commit：`7e10a0ada25ae36b4c983f5fa9905f227febf623`. The following commit records this SHA. The seal commit is not moved.
