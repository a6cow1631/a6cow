# tick-volume-abs-change-twelfth-diff-htf — Track 1 TVAC12

整理時間：2026-12-12 17:38（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-twelfth-diff-htf-3a4a`  
Local seal：ZERO_FAMILY_EXHAUSTED 0／24 after local prescreen 1／6.  
Screen commit：`9ea4bdea3b45dfe0c2f730c7ce18dea411ade9c3`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud ZERO_FAMILY_EXHAUSTED is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1159 TVAC11：local seal PRESCREEN_FAIL 0／6；accepted head `229c58279f5199e8679d922791d434da2d07b811`
- Seal SHA `f92316fd0857ed0538fec2991f6e86fefcb6963f`
- Merge-base of #1159 stayed `d77a0ce37865e237a728467c07d991974600ef01`
- This tip merge-base equals the #1159 head. Git base equals that head.
- #1158 local seal stays accepted. That seal was not reopened.
- #1160 local seal stays accepted. That seal was not reopened.
- GitHub stack：attached above #1159, position 35 of 35. Stack object number 1120.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is an ancestor because this tip is based on the accepted #1159 head. #1101 stays a separate seal.
- Eleventh-diff was not reopened. Tenth-diff, ninth-diff, eighth-diff, seventh-diff, crackle, snap, jerk, accel, median-time, late-share, trough-lag, peak-lag, and dir-sign-run were not reopened.
- Dir-sign-run stays a held rename of sealed #1135 stay-run. Turn-density stays closed.
- Held tips stay held, including pop, #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- Pop stays held. Its positive sixth-difference share cleared the share gates, but its size form Spearman versus sealed crackle size is ≈0.995665 / 0.995668, at or above 0.995. No pop PR.
- Twelfth-diff is the positive twelfth-difference share of absolute tick-volume changes. It is not a rename or rescale of sealed #1159, sealed #1157, sealed #1155, sealed #1154, sealed #1151, sealed #1150, sealed #1149, sealed #1148, sealed #1147, held pop share, held expand share, or sealed price jerk.
- The written size-form hold is versus a sealed size form. The size-form hold versus a sealed size form did not fire. The handed family is the positive twelfth-difference share.

## 機制
- Live series：sign(window close displacement) × share of look-window absolute tick-volume changes whose twelfth difference is positive.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Twelfth-diff is the share of those absolute changes where the change in the eleventh difference is positive.
- Sealed #1159 is the positive eleventh-difference share of the same absolute changes. Sealed #1157 is the positive tenth-difference share. Sealed #1155 is the positive ninth-difference share. Sealed #1154 is the positive eighth-difference share. Sealed #1151 is the positive seventh-difference share. Sealed #1150 is the positive fifth-difference share. Sealed #1149 is the positive fourth-difference share. Sealed #1148 is the positive third-difference share. Sealed #1147 is the positive second-difference share. Sealed price jerk is the acceleration of log returns. Held pop is the positive sixth-difference share.
- Level is the rolling mean of that share. Floor 0.50.
- `compute_tvac12_z_level` takes that share and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the binomial probe series, maxdiff 0 on EURUSD and on XAUUSD. The same level matches an iterated twelfth-difference probe, maxdiff 0. Geometry assert GEOM_OK.
- The screened series uses the binomial expansion of the twelfth difference.
- Modes：Tvac12Fail／Tvac12Clear／Tvac12Both
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Local recheck on the sealed wave32 books. H1 resample, min_children=4. The hold did not fire.
- EURUSD H1：n=8297, median ≈0.5000, std ≈0.0309, IQR ≈0.0417, near-median share ≈0.296. Not nearly constant.
- XAUUSD H1：n=8294, median ≈0.4962, std ≈0.0352, IQR ≈0.0492, near-median share ≈0.187. Not nearly constant.
- Cloud probe n was 8295 and 8285. Local n matches the runner H1 resample.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.

## Neighbor hold
Local H1 unsigned level Spearman / sampled pair inversion, seed 1161. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01. Standing inverse is |Spearman| ≥0.995. Both readings were evaluated. Neither fired.
- Versus sealed #1159 ≈−0.0618 / 0.5184 and ≈−0.0324 / 0.5112. Cloud was ≈−0.0658 / 0.5243 and ≈−0.0413 / 0.5152.
- Versus sealed #1157 ≈−0.7007 / 0.7948 and ≈−0.7226 / 0.7934. Cloud was ≈−0.7007 / 0.7894 and ≈−0.7222 / 0.7934.
- Versus sealed #1155 ≈0.1541 / 0.4466 and ≈0.0353 / 0.4887. Cloud was ≈0.1576 / 0.4429 and ≈0.0412 / 0.4856.
- Versus sealed #1154 ≈0.4091 / 0.3489 and ≈0.4958 / 0.3095. Cloud was ≈0.4062 / 0.3501 and ≈0.4904 / 0.3161.
- Versus sealed #1151 ≈−0.0957 / 0.5288 and ≈−0.0149 / 0.5098. Cloud was ≈−0.0978 / 0.5353 and ≈−0.0193 / 0.5066.
- Versus held pop share ≈−0.1760 / 0.5629 and ≈−0.2971 / 0.6029. Cloud was ≈−0.1756 / 0.5640 and ≈−0.2930 / 0.6052.
- Versus sealed #1150 ≈0.0960 / 0.4711 and ≈0.0186 / 0.4991. Cloud was ≈0.0970 / 0.4663 and ≈0.0135 / 0.4950.
- Versus sealed #1149 ≈0.0762 / 0.4770 and ≈0.0701 / 0.4708. Cloud was ≈0.0782 / 0.4731 and ≈0.0659 / 0.4771.
- Versus sealed #1148 ≈−0.0333 / 0.5101 and ≈−0.0266 / 0.5082. Cloud was ≈−0.0326 / 0.5113 and ≈−0.0278 / 0.5093.
- Versus sealed #1147 ≈−0.0948 / 0.5300 and ≈0.0245 / 0.4933. Cloud was ≈−0.0970 / 0.5331 and ≈0.0184 / 0.4936.
- Versus sealed #1146 ≈0.0586 / 0.4824 and ≈−0.0110 / 0.5043. Cloud was ≈0.0561 / 0.4802 and ≈−0.0095 / 0.5039.
- Versus sealed #1144 ≈0.0504 / 0.4817 and ≈0.0033 / 0.4967. Cloud was ≈0.0471 / 0.4834 and ≈0.0036 / 0.4994.
- Versus held expand share ≈0.0163 / 0.4961 and ≈0.0407 / 0.4809. Cloud was ≈0.0182 / 0.4936 and ≈0.0367 / 0.4867.
- Versus sealed price jerk ≈−0.1098 / 0.5352 and ≈0.0686 / 0.4678. Cloud was ≈−0.1141 / 0.5396 and ≈0.0693 / 0.4770.
- Complements of those named series also stayed inside the same gates.
- Spearman stayed below 0.995 and above −0.995. Pair inversion stayed above 0.01 and below 0.99. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- Size form recomputed locally: mean absolute twelfth difference divided by mean absolute change, then the rolling mean. Spearman versus every sealed size form stayed below 0.995. Versus sealed accel size ≈0.794199 / 0.789565. Versus sealed jerk size ≈0.866664 / 0.861177. Versus sealed snap size ≈0.908344 / 0.900406. Versus sealed crackle size ≈0.938665 / 0.930259. Cloud crackle size was ≈0.938349 / 0.930385. Versus held pop size ≈0.959239 / 0.952065. Pop size was never sealed. Versus seventh size ≈0.974264 / 0.968477. Seventh size was never sealed. Versus eighth size ≈0.984866 / 0.980847. Eighth size was never sealed. Versus ninth size ≈0.991902 / 0.989554. Ninth size was never sealed. Versus tenth size ≈0.996688 / 0.995608. Tenth size was never sealed. Versus eleventh size ≈0.998986 / 0.998629. Eleventh size was never sealed. SIZE_FORM_SEALED_HITS was empty. The handed family is the positive twelfth-difference share.

## 成績
Local rerun. Cloud ZERO_FAMILY_EXHAUSTED is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=99 e_is=−0.1372；Clear n_is=17 e_is=−0.7437；Both n_is=102 e_is=−0.1661。XAUUSD H1 Fail n_is=95 e_is=−0.0060；Clear n_is=14 e_is=+0.5215；Both n_is=96 e_is=+0.0488。 XAUUSD Clear has e_is>0 but n_is=14, below 50. XAUUSD Both has n_is≥50 and e_is>0, so the full 24 was opened. |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_TVAC12HTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘 | proxy ≈**0.1561%/日** `GBPUSD-TVAC12HTF-H1-Tvac12Both-L24-M2-R48-TS48` n_is=90 e_is=−0.2257 e_oos=+0.4180 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-thirteenth-diff-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_twelfth_diff_htf_2026_12_12/`  
local run log：`research/evidence/_tvac12_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false, source `local_npz_cache_force_fetch_false`. Sealed books `EURUSD_M5_6c37ad6319af.npz`, `XAUUSD_M5_d9213a8896ae.npz`, and `GBPUSD_M5_60a1e904aba4.npz`. Runner evidence rows point at that sealed cache through the local junction, sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`, `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`, and `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, pop, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Thirteenth-diff was not opened.  
ZERO_FAMILY_EXHAUSTED does not upgrade claimable.  
Local seal finished 2026-12-12 17:38 HKT.  
Seal commit：`043daad4ba13e927923fb02f167b4623a3c03d16`. The following commit records this SHA. The seal commit is not moved.
