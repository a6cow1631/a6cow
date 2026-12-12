# tick-volume-abs-change-fifteenth-diff-htf — Track 1 TVAC15

整理時間：2026-12-12 18:03（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-fifteenth-diff-htf-3a4a`  
Local seal：ZERO_FAMILY_EXHAUSTED 0／24 after local prescreen 2／6.  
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
- Pop stays held. Its positive sixth-difference share cleared the share gates, but its size form Spearman versus sealed crackle size is at or above 0.995. No pop PR.
- Fifteenth-diff is the positive fifteenth-difference share of absolute tick-volume changes. It is not a rename or rescale of sealed #1164, sealed #1163, sealed #1161, sealed #1159, sealed #1157, sealed #1155, sealed #1154, sealed #1151, sealed #1150, sealed #1149, sealed #1148, sealed #1147, held pop share, held expand share, or sealed price jerk.
- The fifteenth size form Spearman versus sealed crackle size is ≈0.906495 / 0.887786, below 0.995. Versus sealed snap size ≈0.872746 / 0.854328. Versus sealed jerk size ≈0.829466 / 0.811981. Versus sealed accel size ≈0.755742 / 0.739571. Versus fourteenth size ≈0.999245 / 0.999001. Fourteenth size was never sealed. Versus thirteenth size ≈0.997615 / 0.996892. Thirteenth size was never sealed. Versus twelfth size ≈0.994285 / 0.992540. Twelfth size was never sealed. Versus eleventh size ≈0.989665 / 0.986320. Eleventh size was never sealed. Versus tenth size ≈0.983137 / 0.977742. Tenth size was never sealed. Versus ninth size ≈0.974576 / 0.966634. Ninth size was never sealed. Versus eighth size ≈0.963525 / 0.952728. Eighth size was never sealed. Versus seventh size ≈0.949104 / 0.935271. Seventh size was never sealed. Versus held pop size ≈0.930294 / 0.914291. Pop size was never sealed. The written size-form hold is versus a sealed size form. The size-form hold versus a sealed size form did not fire. The handed family is the positive fifteenth-difference share.

## 機制
- Live series：sign(window close displacement) × share of look-window absolute tick-volume changes whose fifteenth difference is positive.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Fifteenth-diff is the share of those absolute changes where the change in the fourteenth difference is positive.
- Sealed #1164 is the positive fourteenth-difference share of the same absolute changes. Sealed #1163 is the positive thirteenth-difference share. Sealed #1161 is the positive twelfth-difference share. Sealed #1159 is the positive eleventh-difference share. Sealed #1157 is the positive tenth-difference share. Sealed #1155 is the positive ninth-difference share. Sealed #1154 is the positive eighth-difference share. Sealed #1151 is the positive seventh-difference share. Sealed #1150 is the positive fifth-difference share. Sealed #1149 is the positive fourth-difference share. Sealed #1148 is the positive third-difference share. Sealed #1147 is the positive second-difference share. Sealed price jerk is the acceleration of log returns. Held pop is the positive sixth-difference share.
- Level is the rolling mean of that share. Floor 0.50.
- `compute_tvac15_z_level` takes that share and signs it by the window close displacement. The strategy calls `compute_tvac15_z_level(bars, look)`.
- Generated level matches the binomial probe and the iterated fifteenth-difference probe, maxdiff 0 on EURUSD and on XAUUSD. Geometry assert GEOM_OK.
- The screened series uses the binomial expansion of the fifteenth difference.
- Modes：Tvac15Fail／Tvac15Clear／Tvac15Both
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Local recheck on the sealed wave32 books. H1 resample min_children=4. The hold did not fire.
- EURUSD H1：n=8297, median 0.5000, std ≈0.0296, IQR ≈0.0417, near-median share ≈0.265. Not nearly constant.
- XAUUSD H1：n=8294, median 0.5000, std ≈0.0342, IQR ≈0.0417, near-median share ≈0.160. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.
- Cloud probe n was 8295 and 8285. Local n is the seal figure.

## Neighbor hold
Local H1 unsigned level Spearman / sampled pair inversion, seed 1165. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01. Standing inverse is |Spearman| ≥0.995. Higher-diff sealed levels matched the iterated-difference series, maxdiff 0.
- Versus sealed #1164 ≈0.0764 / 0.4721 and ≈0.0407 / 0.4876.
- Versus sealed #1163 ≈−0.7383 / 0.8214 and ≈−0.7296 / 0.8063.
- Versus sealed #1161 ≈−0.0696 / 0.5253 and ≈−0.0846 / 0.5246.
- Versus sealed #1159 ≈0.4815 / 0.3060 and ≈0.5517 / 0.2810.
- Versus sealed #1157 ≈0.0038 / 0.4983 and ≈0.0479 / 0.4928.
- Versus sealed #1155 ≈−0.3307 / 0.6236 and ≈−0.2856 / 0.6063.
- Versus sealed #1154 ≈0.0539 / 0.4827 and ≈−0.0657 / 0.5186.
- Versus sealed #1151 ≈0.2450 / 0.4121 and ≈0.2111 / 0.4224.
- Versus held pop share ≈−0.0386 / 0.5126 and ≈0.0377 / 0.4909.
- Versus sealed #1150 ≈−0.1085 / 0.5452 and ≈−0.1476 / 0.5568.
- Versus sealed #1149 ≈−0.0267 / 0.5125 and ≈0.0442 / 0.4819.
- Versus sealed #1148 ≈−0.0066 / 0.5048 and ≈0.0127 / 0.4932.
- Versus sealed #1147 ≈0.0311 / 0.4850 and ≈−0.0195 / 0.5071.
- Versus sealed #1146 ≈−0.0132 / 0.4971 and ≈0.0233 / 0.4874.
- Versus sealed #1144 ≈−0.0138 / 0.4987 and ≈0.0263 / 0.4853.
- Versus held expand share ≈−0.0404 / 0.5151 and ≈0.0578 / 0.4814.
- Versus sealed price jerk ≈0.0378 / 0.4878 and ≈−0.0219 / 0.5058.
- Complements of those named series also stayed inside the same gates.
- Spearman stayed below 0.995 and above −0.995. Pair inversion stayed above 0.01 and below 0.99. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- Size form recomputed locally: mean absolute fifteenth difference divided by mean absolute change, then the rolling mean. Spearman versus every sealed size form stayed below 0.995. Versus sealed accel size ≈0.755742 / 0.739571. Versus sealed jerk size ≈0.829466 / 0.811981. Versus sealed snap size ≈0.872746 / 0.854328. Versus sealed crackle size ≈0.906495 / 0.887786. Versus held pop size ≈0.930294 / 0.914291. Pop size was never sealed. Versus seventh size ≈0.949104 / 0.935271. Seventh size was never sealed. Versus eighth size ≈0.963525 / 0.952728. Eighth size was never sealed. Versus ninth size ≈0.974576 / 0.966634. Ninth size was never sealed. Versus tenth size ≈0.983137 / 0.977742. Tenth size was never sealed. Versus eleventh size ≈0.989665 / 0.986320. Eleventh size was never sealed. Versus twelfth size ≈0.994285 / 0.992540. Twelfth size was never sealed. Versus thirteenth size ≈0.997615 / 0.996892. Thirteenth size was never sealed. Versus fourteenth size ≈0.999245 / 0.999001. Fourteenth size was never sealed. SIZE_FORM_SEALED_HITS was empty. The handed family is the positive fifteenth-difference share.

## 成績
Local rerun. Cloud ZERO_FAMILY_EXHAUSTED is not this seal. Local gate figures match the cloud screen. Cloud is still not the seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=115 e_is=−0.0990；Clear n_is=20 e_is=−0.5600；Both n_is=115 e_is=−0.1251。XAUUSD H1 Fail n_is=102 e_is=+0.0365；Clear n_is=13 e_is=−0.1107；Both n_is=102 e_is=+0.0954。 XAUUSD Fail and Both have n_is≥50 and e_is>0, so the full 24 was opened. |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_TVAC15HTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘 | proxy ≈**0.0415%/日** `GBPUSD-TVAC15HTF-H1-Tvac15Both-L24-M2-R48-TS48` n_is=107 e_is=−0.2936 e_oos=+0.1129 proxy 0.0004147249398388715 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-sixteenth-diff-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_fifteenth_diff_htf_2026_12_12/`  
local run log：`research/evidence/_tvac15_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false, source `local_npz_cache_force_fetch_false`. Sealed books `EURUSD_M5_6c37ad6319af.npz`, `XAUUSD_M5_d9213a8896ae.npz`, `GBPUSD_M5_60a1e904aba4.npz`, and `XAGUSD_M5_ca2670432792.npz`. Runner evidence rows point at that sealed cache through the local junction, sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`, `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`, `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`, and `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, pop, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Sixteenth-diff was not opened.  
ZERO_FAMILY_EXHAUSTED does not upgrade claimable.  
Local seal finished 2026-12-12 18:03 HKT.  
Seal commit：`c69fec19d8cdf010575db392f4733f580511a08b`. The following commit records this SHA. The seal commit is not moved.
