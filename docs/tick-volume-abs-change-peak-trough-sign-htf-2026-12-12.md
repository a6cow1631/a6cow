# tick-volume-abs-change-peak-trough-sign-htf — Track 1 TVACPTSNG

整理時間：2026-12-12 19:31（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-peak-trough-sign-htf-3a4a`  
Local seal：ZERO_FAMILY_EXHAUSTED 0／24 after prescreen 2／6.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud ZERO_FAMILY_EXHAUSTED is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1177 TVACPTS：local seal ZERO_FAMILY_EXHAUSTED 0／24 after local prescreen 1／6；accepted head `e3dcee59f679f93224e5e7db6ed35df9cf2ca9dd`
- Seal SHA `9385fc55dbe0d35a1c581e9d9f57f519fabb980d`
- Merge-base of #1177 stayed `0cb5fc44c01b9df726e8e320ffab5e90d6be347d`
- This tip is built from the #1177 head. #1178 head `637472d6edff05971a3c9c7733c73e1801aadef3` is not an ancestor. Order-family files are not on this tip.
- #1128 is not an ancestor. #1177 seal `9385fc55dbe0d35a1c581e9d9f57f519fabb980d` is an ancestor.
- Peak-trough separation stays sealed. Peak-trough order stays held and was not reopened. Early-share stays held. Twenty-first-diff and later differences stay closed. Look and tot stay locked.
- Pop stays held. #1128 stays held.
- Size-skew, kurtosis, and other higher moments stay closed.
- Run and sign-run features stay closed.
- The coordinator named `tick-volume-abs-change-peak-trough-sign-htf` as the next unused class after skipping the held order name. That name was already recorded on held #1178. That name is the class screened here.
- Peak-trough sign is +1 when the largest look-window absolute tick-volume change occurs after the smallest, −1 when it occurs before, and 0 when the two indices are the same. Level is the rolling mean. Floor −0.01, near the EURUSD median ≈0.000. It is not the held order level, not separation, not peak-lag, and not trough-lag.
- The written size-form hold is versus a sealed size form. Sign Spearman versus sealed crackle, snap, jerk, and accel size forms stayed far below 0.995. SIZE_FORM_SEALED_HITS empty.

## 機制
- Live series：sign(window close displacement) × sign of the index gap between the largest and the smallest look-window absolute tick-volume change.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Sign is `sign(argmax(|Δtv|) − argmin(|Δtv|))`.
- The raw sign equals the sign of the held raw order, maxdiff 0. The live rolling sign level is not a sign, a median threshold, or a zero threshold of the held order level. Sign-of-level maxdiff ≈1.833 on both books. Versus held order level, Spearman ≈0.7076 / 0.6824 and pair inversion ≈0.2293 / 0.2417 at min_children=8. Versus sealed peak-lag level minus sealed trough-lag level, Spearman ≈0.7077 / 0.6825 and inversion ≈0.2293 / 0.2417. Those stay below the 0.995 rescale gate. The transform hold did not fire.
- Sealed #1177 is the absolute gap. Sign versus sealed separation Spearman ≈−0.1029 / −0.1748.
- Sealed #1142 is the peak index alone. Sealed #1143 is the trough index alone. Sign versus sealed peak-lag ≈0.4746 / 0.5078. Versus sealed trough-lag ≈−0.5623 / −0.4792.
- Level is the rolling mean of that sign. Floor −0.01.
- `compute_tvacptsng_z_level` takes that sign and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD. Geometry assert GEOM_OK. Modes TvacptsngFail / TvacptsngClear / TvacptsngBoth.
- H1 look=24 is finite. H4 look=12 is also finite for this class.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud H1 probe min_children=8. Local seal reruns min_children=4.
- Local EURUSD H1：n=8297, median ≈0.0000, std ≈0.4826, IQR ≈0.6667, near-median share ≈0.0588. Not nearly constant.
- Local XAUUSD H1：n=8294, median ≈0.0833, std ≈0.4827, IQR ≈0.8333, near-median share ≈0.0534. Not nearly constant.
- Cloud probe n was 8295 and 8285. Local n is the seal figure.
- Probe versus generated maxdiff 0 on both books at min_children=4. H4 look=12 is finite, EURUSD n=2137, XAUUSD n=2232.
- Raw sign equals sign of held raw order, maxdiff 0. Sign-of-level maxdiff ≈1.833. Local min_children=4 Spearman versus held order ≈0.7080 / 0.6841, inversion ≈0.2292 / 0.2412. Versus sealed peak-lag minus trough-lag ≈0.7081 / 0.6842, inversion ≈0.2292 / 0.2408. The monotonic rescale hold did not fire.

## Neighbor gates
Cloud H1 Spearman, min_children=8. Hold if nearly constant, monotonic rescale Spearman ≥0.995 with pair inversion ≤0.01, near-perfect inverse, or near complement. The hold did not fire.
- held order level ≈0.7076 / 0.6824, inversion ≈0.2293 / 0.2417
- sealed peak-lag minus trough-lag ≈0.7077 / 0.6825, inversion ≈0.2293 / 0.2417
- sealed #1177 separation ≈−0.1029 / −0.1748
- sealed #1142 peak-lag ≈0.4746 / 0.5078
- sealed #1143 trough-lag ≈−0.5623 / −0.4792
- sealed #1175 time-centroid ≈0.4187 / 0.4498
- sealed #1144 late-share ≈0.4179 / 0.4517
- sealed #1146 median-time ≈0.4061 / 0.4539
- sealed #1141 last-to-mean ≈0.3406 / 0.3539
- held early-share ≈−0.4179 / −0.4517
- held pop share ≈−0.1044 / −0.0160
- held #1082 volume late share ≈0.3380 / 0.4158
- volume-time centroid ≈0.3375 / 0.4179
- sealed crackle size ≈0.0332 / 0.0475
- sealed snap size ≈0.0356 / 0.0435
- sealed jerk size ≈0.0519 / 0.0534
- sealed accel size ≈0.0585 / 0.0529

SHARE_HOLD false. SEALED_SIZE_HOLD false. TRANSFORM_HOLD false. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.

## Cloud screen
Cloud screen is not the seal. Source `local_npz_cache_force_fetch_false`.
Cloud prescreen hits 2/6. EURUSD H1 Fail n_is=95 e_is=−0.1011；Clear n_is=12 e_is=+0.0464；Both n_is=95 e_is=−0.1011. XAUUSD H1 Fail n_is=107 e_is=+0.0709；Clear n_is=14 e_is=+0.4541；Both n_is=107 e_is=+0.0709. XAUUSD Fail and Both cleared n_is≥50 and e_is>0, so the full 24 opened.
Full 24 pass 0/24. `THICK_EDGE_TVACPTSNGHTF_ZERO_FAMILY_EXHAUSTED`.
Best nonpass proxy ≈0.0565%/day on `GBPUSD-TVACPTSNGHTF-H1-TvacptsngClear-L24-M2-R48-TS48`, n_is=13, e_is=+0.1644, e_oos=+1.8467, proxy 0.000565261115722215, not admitted. No passer cleared 0.611%/day.
Claimable stays 0.2782. ENABLE=false. near_0p61_claim=false. success_claim_3y_100x=false.
Cloud log `research/evidence/_tvacptsng_prescreen_run.log` left uncommitted. Probe `lib/a6research/scripts/_probe_tvacptsng.py` and probe log left uncommitted. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_peak_trough_sign_htf_2026_12_12/`.
Runner next family, not opened: `tick-volume-abs-change-peak-trough-switch-htf`.
Cloud screen SHA is recorded by the following commit. The screen commit is not moved.
Do not merge. Peak-trough order stays held. Early-share stays held. #1128 and pop stay held. Separation stays sealed. No second tip.
Cloud screen SHA `bf5620446bbc83a8d090be85fed6a0ae6b19a299`.

## Local screen
Cloud ZERO_FAMILY_EXHAUSTED is not this seal. Local gate figures match the cloud screen. Cloud is still not the seal.
Source `local_npz_cache_force_fetch_false`. Bar hashes `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12` and `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`.
Local prescreen hits 2/6. EURUSD H1 Fail n_is=95 e_is=−0.1011；Clear n_is=12 e_is=+0.0464；Both n_is=95 e_is=−0.1011. XAUUSD H1 Fail n_is=107 e_is=+0.0709；Clear n_is=14 e_is=+0.4541；Both n_is=107 e_is=+0.0709. XAUUSD Fail and Both cleared n_is≥50 and e_is>0, so the full 24 opened.
Full 24 pass 0/24. `THICK_EDGE_TVACPTSNGHTF_ZERO_FAMILY_EXHAUSTED`.
Best nonpass proxy ≈0.0565%/day on `GBPUSD-TVACPTSNGHTF-H1-TvacptsngClear-L24-M2-R48-TS48`, n_is=13, e_is=+0.1644, e_oos=+1.8467, proxy 0.000565261115722215, not admitted. No passer cleared 0.611%/day.
Claimable stays 0.2782. ENABLE=false. near_0p61_claim=false. success_claim_3y_100x=false.
Local log `research/evidence/_tvacptsng_seal_run.log`. Local recheck log `research/evidence/_tvacptsng_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_peak_trough_sign_htf_2026_12_12/`.
Runner next family, not opened: `tick-volume-abs-change-peak-trough-switch-htf`.
Cloud screen SHA `bf5620446bbc83a8d090be85fed6a0ae6b19a299`. Local seal commit `562176ee5c50dd7f98baeb5467059e2b735ab1d7`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Peak-trough order stays held. Early-share stays held. #1128 and pop stay held. Separation stays sealed. Peak-trough-switch stays unopened. No second tip.
