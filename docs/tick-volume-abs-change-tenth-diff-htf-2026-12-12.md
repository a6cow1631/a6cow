# tick-volume-abs-change-tenth-diff-htf — Track 1 TVAC10

整理時間：2026-12-12 17:16（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-tenth-diff-htf-3a4a`  
Open tip：records the seal SHA below  
Screen commit：`0dd24b15b8d6121c879ec9addd3c3abe1a951ac2`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud ZERO_FAMILY_EXHAUSTED is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1155 TVAC9：local seal PRESCREEN_FAIL 0／6；accepted head `e6d0b589c413a5678516c90d2642f94ea3733fb7`
- Seal SHA `103101a19c14b41a25707246718d482701e2d893`
- Merge-base of #1155 stayed `616c40e7178586c0a2bfa3b8b2a3cf89e8c8febf`
- This tip merge-base equals the #1155 head. Git base equals that head.
- GitHub stack：attached above #1155, position 33 of 33. Stack object number 1120.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Ninth-diff was not reopened. Eighth-diff, seventh-diff, crackle, snap, jerk, accel, median-time, late-share, trough-lag, peak-lag, and dir-sign-run were not reopened.
- Dir-sign-run stays a held rename of sealed #1135 stay-run. Turn-density stays closed.
- Held tips stay held, including pop, #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- Pop stays held. Its positive sixth-difference share cleared the share gates, but its size form Spearman versus sealed crackle size is ≈0.995665 / 0.995668, at or above 0.995. No pop PR.
- Tenth-diff is the positive tenth-difference share of absolute tick-volume changes. It is not a rename or rescale of sealed #1155, sealed #1154, sealed #1151, sealed #1150, sealed #1149, sealed #1148, sealed #1147, held pop share, held expand share, or sealed price jerk.
- The written size-form hold is versus a sealed size form. The size-form hold versus a sealed size form did not fire. The handed family is the positive tenth-difference share.

## 機制
- Live series：sign(window close displacement) × share of look-window absolute tick-volume changes whose tenth difference is positive.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Tenth-diff is the share of those absolute changes where the change in the ninth difference is positive.
- Sealed #1155 is the positive ninth-difference share of the same absolute changes. Sealed #1154 is the positive eighth-difference share. Sealed #1151 is the positive seventh-difference share. Sealed #1150 is the positive fifth-difference share. Sealed #1149 is the positive fourth-difference share. Sealed #1148 is the positive third-difference share. Sealed #1147 is the positive second-difference share. Sealed price jerk is the acceleration of log returns. Held pop is the positive sixth-difference share.
- Level is the rolling mean of that share. Floor 0.50.
- `compute_tvac10_z_level` takes that share and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0. Geometry assert GEOM_OK.
- Modes：Tvac10Fail／Tvac10Clear／Tvac10Both
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Local recheck on the sealed wave32 books. H1 resample, min_children=4. The hold did not fire.
- EURUSD H1：n=8297, median ≈0.5000, std ≈0.0327, IQR ≈0.0417, near-median share ≈0.302. Not nearly constant.
- XAUUSD H1：n=8294, median ≈0.5064, std ≈0.0373, IQR ≈0.0513, near-median share ≈0.215. Not nearly constant.
- Cloud probe n was 8295 and 8285. Local n matches the runner H1 resample.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.

## Neighbor hold
Local H1 unsigned level Spearman / sampled pair inversion, seed 1157. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01. Standing inverse is |Spearman| ≥0.995. Both readings were evaluated. Neither fired.
- Versus sealed #1155 ≈−0.0776 / 0.5252 and ≈−0.0079 / 0.5047. Cloud was ≈−0.0812 / 0.5294 and ≈−0.0081 / 0.5021.
- Versus sealed #1154 ≈−0.6066 / 0.7345 and ≈−0.7220 / 0.7858. Cloud was ≈−0.6047 / 0.7337 and ≈−0.7190 / 0.7826.
- Versus sealed #1151 ≈0.0453 / 0.4844 and ≈−0.0283 / 0.5047. Cloud was ≈0.0455 / 0.4837 and ≈−0.0234 / 0.5083.
- Versus held pop share ≈0.3106 / 0.3892 and ≈0.4553 / 0.3337. Cloud was ≈0.3106 / 0.3880 and ≈0.4576 / 0.3353.
- Versus sealed #1150 ≈−0.0423 / 0.5200 and ≈−0.0187 / 0.5069. Cloud was ≈−0.0410 / 0.5146 and ≈−0.0098 / 0.5036.
- Versus sealed #1149 ≈−0.1482 / 0.5549 and ≈−0.1308 / 0.5484. Cloud was ≈−0.1510 / 0.5522 and ≈−0.1352 / 0.5465.
- Versus sealed #1148 ≈0.0391 / 0.4816 and ≈−0.0008 / 0.4989. Cloud was ≈0.0376 / 0.4873 and ≈−0.0047 / 0.5017.
- Versus sealed #1147 ≈0.0726 / 0.4736 and ≈0.0314 / 0.4866. Cloud was ≈0.0757 / 0.4742 and ≈0.0297 / 0.4903.
- Versus sealed #1146 ≈−0.0024 / 0.4967 and ≈0.0326 / 0.4849. Cloud was ≈0.0003 / 0.5002 and ≈0.0292 / 0.4900.
- Versus sealed #1144 ≈−0.0139 / 0.4987 and ≈0.0255 / 0.4864. Cloud was ≈−0.0106 / 0.5041 and ≈0.0215 / 0.4929.
- Versus held expand share ≈0.0135 / 0.4943 and ≈0.0033 / 0.5043. Cloud was ≈0.0130 / 0.4952 and ≈0.0079 / 0.4970.
- Versus sealed price jerk ≈0.0888 / 0.4672 and ≈0.0246 / 0.4899. Cloud was ≈0.0929 / 0.4678 and ≈0.0300 / 0.4897.
- Complements of those named series also stayed inside the same gates.
- Spearman stayed below 0.995 and above −0.995. Pair inversion stayed above 0.01 and below 0.99. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- Size form recomputed locally: mean absolute tenth difference divided by mean absolute change, then the rolling mean. Spearman versus every sealed size form stayed below 0.995. Versus sealed accel size ≈0.824548 / 0.826222. Versus sealed jerk size ≈0.894560 / 0.895392. Versus sealed snap size ≈0.933723 / 0.931532. Versus sealed crackle size ≈0.960158 / 0.957190. Cloud crackle size was ≈0.959958 / 0.957330. Versus held pop size ≈0.977302 / 0.974735. Pop size was never sealed. Versus seventh size ≈0.988402 / 0.986451. Seventh size was never sealed. Versus eighth size ≈0.995370 / 0.994443. Eighth size was never sealed. Versus ninth size ≈0.998612 / 0.998290. Ninth size was never sealed. SIZE_FORM_SEALED_HITS was empty. The handed family is the positive tenth-difference share.

## 成績
Local rerun. Cloud ZERO_FAMILY_EXHAUSTED is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=104 e_is=−0.2625；Clear n_is=15 e_is=−0.4447；Both n_is=105 e_is=−0.2139。XAUUSD H1 Fail n_is=106 e_is=+0.0349 e_oos=−0.0823；Clear n_is=24 e_is=−0.3972；Both n_is=111 e_is=+0.0636 e_oos=−0.0450。 XAUUSD Fail and XAUUSD Both have n_is≥50 and e_is>0. Neither passes IS-stable. |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_TVAC10HTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘 | proxy ≈**0.0251%/日** `GBPUSD-TVAC10HTF-H1-Tvac10Fail-L24-M2-R48-TS48` n_is=109 e_is=−0.3430 e_oos=+0.1138 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-eleventh-diff-htf`（本席未開） |

H4 cells scanned with n_is=0, matching the cloud screen. Full 24 passers 0.

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_tenth_diff_htf_2026_12_12/`  
local run log：`research/evidence/_tvac10_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false, source `local_npz_cache_force_fetch_false`. Sealed books `EURUSD_M5_6c37ad6319af.npz` and `XAUUSD_M5_d9213a8896ae.npz`. Runner evidence rows point at that sealed cache through the local junction, sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12` and `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, pop, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Eleventh-diff was not opened.  
ZERO_FAMILY_EXHAUSTED does not upgrade claimable.  
Local seal finished 2026-12-12 17:16 HKT.
Seal commit：`c3a1dff7d3e937d5f1840e29bdfb3c8e965f09d4`. The following commit records this SHA. The seal commit is not moved.
