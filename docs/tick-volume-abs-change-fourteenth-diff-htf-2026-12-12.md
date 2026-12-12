# tick-volume-abs-change-fourteenth-diff-htf — Track 1 TVAC14

整理時間：2026-12-12 17:55（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-fourteenth-diff-htf-3a4a`  
Local seal：ZERO_FAMILY_EXHAUSTED 0／24 after local prescreen 2／6.  
Screen commit：`280ef8bab569132222910535c1c23d4f6bb3d5d7`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud ZERO_FAMILY_EXHAUSTED is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1163 TVAC13：local seal PRESCREEN_FAIL 0／6；accepted head `9e0a263160a78a1f50bea1a6eb478471ae20652b`
- Seal SHA `7e10a0ada25ae36b4c983f5fa9905f227febf623`
- Merge-base of #1163 stayed `eb909cde1fab322e7d0cb142fdcbdb2e6790860c`
- This tip merge-base equals the #1163 head. Git base equals that head.
- #1162 local seal stays accepted. That seal was not reopened.
- GitHub stack：attached above #1163, position 37 of 37. Stack object number 1120.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Thirteenth-diff was not reopened. Twelfth-diff, eleventh-diff, tenth-diff, ninth-diff, eighth-diff, seventh-diff, crackle, snap, jerk, accel, median-time, late-share, trough-lag, peak-lag, and dir-sign-run were not reopened.
- Dir-sign-run stays a held rename of sealed #1135 stay-run. Turn-density stays closed.
- Held tips stay held, including pop, #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- Pop stays held. Its positive sixth-difference share cleared the share gates, but its size form Spearman versus sealed crackle size is at or above 0.995. No pop PR.
- Fourteenth-diff is the positive fourteenth-difference share of absolute tick-volume changes. It is not a rename or rescale of sealed #1163, sealed #1161, sealed #1159, sealed #1157, sealed #1155, sealed #1154, sealed #1151, sealed #1150, sealed #1149, sealed #1148, sealed #1147, held pop share, held expand share, or sealed price jerk.
- The fourteenth size form Spearman versus sealed crackle size is ≈0.917177 / 0.902257, below 0.995. Versus sealed snap size ≈0.884292 / 0.869616. Versus sealed jerk size ≈0.841381 / 0.828494. Versus sealed accel size ≈0.767730 / 0.755933. Versus thirteenth size ≈0.999173 / 0.998913. Thirteenth size was never sealed. Versus twelfth size ≈0.997361 / 0.996550. Twelfth size was never sealed. Versus eleventh size ≈0.993688 / 0.991618. Eleventh size was never sealed. Versus tenth size ≈0.988529 / 0.984814. Tenth size was never sealed. Versus ninth size ≈0.981018 / 0.975199. Ninth size was never sealed. Versus eighth size ≈0.971149 / 0.962793. Eighth size was never sealed. Versus seventh size ≈0.957807 / 0.946948. Seventh size was never sealed. Versus held pop size ≈0.940069 / 0.927199. Pop size was never sealed. The written size-form hold is versus a sealed size form. The size-form hold versus a sealed size form did not fire. The handed family is the positive fourteenth-difference share.

## 機制
- Live series：sign(window close displacement) × share of look-window absolute tick-volume changes whose fourteenth difference is positive.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Fourteenth-diff is the share of those absolute changes where the change in the thirteenth difference is positive.
- Sealed #1163 is the positive thirteenth-difference share of the same absolute changes. Sealed #1161 is the positive twelfth-difference share. Sealed #1159 is the positive eleventh-difference share. Sealed #1157 is the positive tenth-difference share. Sealed #1155 is the positive ninth-difference share. Sealed #1154 is the positive eighth-difference share. Sealed #1151 is the positive seventh-difference share. Sealed #1150 is the positive fifth-difference share. Sealed #1149 is the positive fourth-difference share. Sealed #1148 is the positive third-difference share. Sealed #1147 is the positive second-difference share. Sealed price jerk is the acceleration of log returns. Held pop is the positive sixth-difference share.
- Level is the rolling mean of that share. Floor 0.50.
- `compute_tvac14_z_level` takes that share and signs it by the window close displacement. The strategy calls `compute_tvac14_z_level(bars, look)`.
- Generated level matches the binomial probe and the iterated fourteenth-difference probe, maxdiff 0 on EURUSD and on XAUUSD. Geometry assert GEOM_OK.
- The screened series uses the binomial expansion of the fourteenth difference.
- Modes：Tvac14Fail／Tvac14Clear／Tvac14Both
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Local recheck on the sealed wave32 books. H1 resample min_children=4. The hold did not fire.
- EURUSD H1：n=8297, median 0.5000, std ≈0.0304, IQR ≈0.0417, near-median share ≈0.357. Not nearly constant.
- XAUUSD H1：n=8294, median 0.5000, std ≈0.0347, IQR ≈0.0463, near-median share ≈0.237. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.
- Cloud probe n was 8295 and 8285. Local n is the seal figure.

## Neighbor hold
Local H1 unsigned level Spearman / sampled pair inversion, seed 1164. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01. Standing inverse is |Spearman| ≥0.995. Higher-diff sealed levels matched the iterated-difference series, maxdiff 0.
- Versus sealed #1163 ≈−0.0223 / 0.5104 and ≈−0.0135 / 0.5043.
- Versus sealed #1161 ≈−0.6570 / 0.7740 and ≈−0.7509 / 0.8178.
- Versus sealed #1159 ≈0.0095 / 0.4940 and ≈−0.0166 / 0.5019.
- Versus sealed #1157 ≈0.4175 / 0.3418 and ≈0.5270 / 0.3032.
- Versus sealed #1155 ≈−0.0605 / 0.5231 and ≈−0.0169 / 0.5057.
- Versus sealed #1154 ≈−0.2205 / 0.5784 and ≈−0.3729 / 0.6330.
- Versus sealed #1151 ≈0.0264 / 0.4933 and ≈0.0032 / 0.4978.
- Versus held pop share ≈0.0607 / 0.4787 and ≈0.2390 / 0.4188.
- Versus sealed #1150 ≈−0.0539 / 0.5243 and ≈0.0273 / 0.4936.
- Versus sealed #1149 ≈−0.0201 / 0.5095 and ≈−0.0453 / 0.5173.
- Versus sealed #1148 ≈−0.0190 / 0.4986 and ≈0.0338 / 0.4861.
- Versus sealed #1147 ≈0.0545 / 0.4819 and ≈0.0187 / 0.4946.
- Versus sealed #1146 ≈−0.0519 / 0.5190 and ≈−0.0109 / 0.4982.
- Versus sealed #1144 ≈−0.0591 / 0.5220 and ≈−0.0216 / 0.5018.
- Versus held expand share ≈0.0061 / 0.5032 and ≈−0.0643 / 0.5289.
- Versus sealed price jerk ≈0.0970 / 0.4659 and ≈−0.0305 / 0.5098.
- Complements of those named series also stayed inside the same gates.
- Spearman stayed below 0.995 and above −0.995. Pair inversion stayed above 0.01 and below 0.99. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- Size form recomputed locally: mean absolute fourteenth difference divided by mean absolute change, then the rolling mean. Spearman versus every sealed size form stayed below 0.995. Versus sealed accel size ≈0.767730 / 0.755933. Versus sealed jerk size ≈0.841381 / 0.828494. Versus sealed snap size ≈0.884292 / 0.869616. Versus sealed crackle size ≈0.917177 / 0.902257. Versus held pop size ≈0.940069 / 0.927199. Pop size was never sealed. Versus seventh size ≈0.957807 / 0.946948. Seventh size was never sealed. Versus eighth size ≈0.971149 / 0.962793. Eighth size was never sealed. Versus ninth size ≈0.981018 / 0.975199. Ninth size was never sealed. Versus tenth size ≈0.988529 / 0.984814. Tenth size was never sealed. Versus eleventh size ≈0.993688 / 0.991618. Eleventh size was never sealed. Versus twelfth size ≈0.997361 / 0.996550. Twelfth size was never sealed. Versus thirteenth size ≈0.999173 / 0.998913. Thirteenth size was never sealed. SIZE_FORM_SEALED_HITS was empty. The handed family is the positive fourteenth-difference share.

## 成績
Local rerun. Cloud ZERO_FAMILY_EXHAUSTED is not this seal. Local gate figures match the cloud screen. Cloud is still not the seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=117 e_is=−0.2111；Clear n_is=19 e_is=−0.1519；Both n_is=117 e_is=−0.1855。XAUUSD H1 Fail n_is=88 e_is=+0.0560；Clear n_is=6 e_is=−0.4435；Both n_is=88 e_is=+0.0560。 XAUUSD Fail and Both have n_is≥50 and e_is>0, so the full 24 was opened. |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_TVAC14HTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘 | proxy ≈**0.0179%/日** `XAUUSD-TVAC14HTF-H1-Tvac14Clear-L24-M2-R48-TS48` n_is=6 e_is=−0.4435 e_oos=+0.4382 proxy 0.00017933918041914147 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-fifteenth-diff-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_fourteenth_diff_htf_2026_12_12/`  
local run log：`research/evidence/_tvac14_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false, source `local_npz_cache_force_fetch_false`. Sealed books `EURUSD_M5_6c37ad6319af.npz`, `XAUUSD_M5_d9213a8896ae.npz`, `GBPUSD_M5_60a1e904aba4.npz`, and `XAGUSD_M5_ca2670432792.npz`. Runner evidence rows point at that sealed cache through the local junction, sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`, `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`, `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`, and `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, pop, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Fifteenth-diff was not opened.  
ZERO_FAMILY_EXHAUSTED does not upgrade claimable.  
Local seal finished 2026-12-12 17:55 HKT.  
Seal commit：`abbe33491b71ff0835b6772138d0d549730eb00b`. The following commit records this SHA. The seal commit is not moved.
