# tick-volume-abs-change-half-window-iqr-ratio-htf — Track 1 TVACHWIQRR

整理時間：2026-12-12 21:10（香港時間 UTC+8）  
Worker：cloud agent · Exness M5 cache  
Branch：`cursor/tick-volume-abs-change-half-window-iqr-ratio-htf-3a4a`  
Cloud screen：ZERO_FAMILY_EXHAUSTED 0／24 after prescreen 1／6.  
Cloud screen SHA `39071d02d70ffbf04df73336057f10204ba19af6`. Cloud screen is not the seal. Hand this tip for the local desk seal on DESKTOP-PKSLKH3.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Geometry is not a daily rate.

## Upstream
- #1198 TVACHWMINR：local seal ZERO_FAMILY_EXHAUSTED 0／24. Accepted head `131c42f15e5d7cbddaf17f6113dcd5ccb0e506aa`
- Seal SHA `9aa4a2d22ea79b940b8cdce385e4154da96534f7`
- This tip is built from the #1198 head. Merge-base equals that accepted head.
- Held #1178 is not a base. Floor-isolation and order stay held. Half-window min ratio, median ratio, max ratio, and size ratio were not reopened.
- The peak-trough family stays closed. Twenty-first-diff and later differences stay closed.
- Pop stays held. #1128 stays held.
- Size-skew, kurtosis, and other higher moments stay closed.
- Run and sign-run features stay closed.
- The accepted #1198 runner still names `tick-volume-abs-change-half-window-iqr-ratio-htf`. Identity, geometry, and neighbor gates cleared, so this class opened.
- Half-window IQR ratio is the later-half interquartile range of absolute tick-volume changes divided by the earlier-half interquartile range. The split uses the sealed late-share midpoint. A non-positive earlier-half IQR scores 0. Level is the rolling mean. Floor 1.28, near the EURUSD median ≈1.275. It is not sealed #1198 min-ratio, not sealed #1196 median-ratio, not sealed #1194 max-ratio, and not sealed #1192 size-ratio. Cloud H1 Spearman versus sealed #1198 ≈0.0839 / 0.0755. Inversion ≈0.4722 / 0.4748. Versus sealed #1196 ≈0.5173 / 0.6042. Inversion ≈0.3192 / 0.2849. Versus sealed #1194 ≈0.6877 / 0.6506. Inversion ≈0.2484 / 0.2656. Versus sealed #1192 ≈0.7543 / 0.7855. Inversion ≈0.2172 / 0.2024. The monotonic rescale hold did not fire.
- Size-form Spearman versus sealed crackle, snap, jerk, accel, max-share, median-gap, size dispersion, size skew, last-to-mean, and the four sealed half-window ratios stayed below 0.995. Closest sealed size form besides those four half-window ratios was sealed median-gap ≈0.6069 / 0.6214.

## Mechanism
- Live series：sign(window close displacement) × half-window IQR ratio.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Split the finite look-window absolute changes at `len // 2`, the sealed late-share midpoint. Half-window IQR ratio is the later-half IQR divided by the earlier-half IQR. IQR is `percentile 75 − percentile 25`. Requires `len(vals) >= 4` and each half at least 2.
- Sealed #1192 is the later-half mean divided by the earlier-half mean. Sealed #1194 is the later-half peak divided by the earlier-half peak. Sealed #1196 is the later-half median divided by the earlier-half median. Sealed #1198 is the later-half trough divided by the earlier-half trough. The IQR ratio is not a rescale of those series on this line.
- Level is the rolling mean of that ratio. Floor 1.28.
- `compute_tvachwiqrr_z_level` takes that ratio and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD, at min_children=8 and at screen min_children=4. Geometry assert GEOM_OK. Modes TvacHwiqrrFail / TvacHwiqrrClear / TvacHwiqrrBoth.
- H1 look=24 is finite. H4 look=12 is also finite for this class.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud H1 probe min_children=8.
- EURUSD H1：n=8295, median ≈1.2752, std ≈0.5998, IQR ≈0.5471, near-median share ≈0.018. Not nearly constant. p10 ≈0.8790, p90 ≈2.0446.
- XAUUSD H1：n=8285, median ≈1.2497, std ≈0.5555, IQR ≈0.5516, near-median share ≈0.017. Not nearly constant. p10 ≈0.8482, p90 ≈2.0893.
- Probe versus generated maxdiff 0 on both books at min_children=8 and at screen min_children=4. Sealed #1198 min-ratio rebuild maxdiff 0. Sealed #1196 median-ratio rebuild maxdiff 0. Sealed #1194 max-ratio rebuild maxdiff 0. Sealed #1192 size-ratio rebuild maxdiff 0. Live level differs from those sealed series, maxdiff ≈44.40 / 45.11 versus min-ratio, ≈4.20 / 3.92 versus median-ratio, ≈11.06 / 7.19 versus max-ratio, and ≈3.07 / 2.10 versus size-ratio. H4 look=12 is finite, EURUSD n=2137, XAUUSD n=2232.

## Neighbor gates
Cloud H1 Spearman, min_children=8. Hold if nearly constant, monotonic rescale Spearman ≥0.995 with pair inversion ≤0.01, |Spearman| ≥0.995, near-perfect inverse, or near complement. The hold did not fire against sealed #1198 min-ratio, sealed #1196 median-ratio, sealed #1194 max-ratio, sealed #1192 size-ratio, sealed #1144 late-share, sealed #1175 time-centroid, sealed #1146 median-time, sealed #1142 peak-lag, sealed #1190 post-peak-share, sealed #1188 isolation, sealed #1186 contrast, sealed #1184 margin, sealed #1181 switch, sealed #1179 sign, sealed #1177 separation, or held #1178 order.
- sealed #1198 min-ratio ≈0.0839 / 0.0755, inversion ≈0.4722 / 0.4748
- sealed #1196 median-ratio ≈0.5173 / 0.6042, inversion ≈0.3192 / 0.2849
- sealed #1194 max-ratio ≈0.6877 / 0.6506, inversion ≈0.2484 / 0.2656
- sealed #1192 size-ratio ≈0.7543 / 0.7855, inversion ≈0.2172 / 0.2024
- sealed #1144 late-share ≈0.6198 / 0.6983, inversion ≈0.2758 / 0.2437
- held early-share ≈−0.6198 / −0.6983, inversion ≈0.7242 / 0.7563. Not a near-perfect inverse.
- sealed #1175 time-centroid ≈0.6079 / 0.6888, inversion ≈0.2799 / 0.2471
- sealed #1146 median-time ≈0.5861 / 0.6537, inversion ≈0.2884 / 0.2624
- sealed #1142 peak-lag ≈0.3885 / 0.4725, inversion ≈0.3668 / 0.3376
- sealed #1190 post-peak-share ≈−0.2085 / −0.2988, inversion ≈0.5698 / 0.6005
- sealed #1143 trough-lag ≈−0.0546 / −0.0734
- sealed last-to-mean ≈0.4838 / 0.5569
- sealed #1188 isolation ≈0.1944 / −0.0078
- sealed #1186 contrast ≈0.4017 / 0.3184
- sealed #1184 margin ≈0.1516 / 0.1236
- sealed #1181 switch ≈−0.0365 / −0.1249
- sealed #1179 sign ≈0.2599 / 0.2784
- sealed #1177 separation ≈−0.0021 / −0.0220
- held #1178 order ≈0.2822 / 0.3720
- held pop share ≈−0.0374 / −0.0272
- held volume late-share #1082 ≈0.5680 / 0.6378
- sealed max-share ≈0.3646 / 0.2217
- sealed median-gap ≈0.6069 / 0.6214
- sealed size dispersion ≈0.3886 / 0.2893
- sealed size skew ≈0.3550 / 0.2094
- sealed crackle size ≈0.0796 / 0.0982
- sealed snap size ≈0.0727 / 0.0944
- sealed jerk size ≈0.0743 / 0.0998
- sealed accel size ≈0.0537 / 0.1056

SHARE_HOLD false. NAMED_HOLD false. SEALED_SIZE_HOLD false. ABS_IDENTITY_HOLD false. IQR_RATIO_HOLD false. SURVIVOR. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.

Screen resample min_children=4 reprint, not the identity gate: versus sealed #1198 ≈0.0845 / 0.0740. Versus sealed #1196 ≈0.5179 / 0.6071. Versus sealed #1194 ≈0.6872 / 0.6512. Versus sealed #1192 ≈0.7546 / 0.7864. Holds still did not fire.

## Cloud screen
Cloud screen is not the seal. Source `local_npz_cache_force_fetch_false`.
Cloud prescreen hits 1/6. EURUSD H1 Fail n_is=116 e_is=−0.0009；Clear n_is=30 e_is=+0.0718；Both n_is=123 e_is=+0.0038. XAUUSD H1 Fail n_is=106 e_is=−0.1465；Clear n_is=35 e_is=−0.0161；Both n_is=114 e_is=−0.1332. The standing hit rule fired on `EURUSD-TVACHWIQRRHTF-H1-TvacHwiqrrBoth-L24-M2-R48-TS48` because n_is≥50 and e_is>0, so the full 24 opened. EURUSD H1 Clear has e_is>0 but n_is=30, below the count gate.
`THICK_EDGE_TVACHWIQRRHTF_ZERO_FAMILY_EXHAUSTED`. Pass 0/24.
Best nonpass proxy ≈0.0432%/day on `GBPUSD-TVACHWIQRRHTF-H1-TvacHwiqrrClear-L24-M2-R48-TS48`, n_is=28, e_is=−0.2573, e_oos=+0.4704, proxy 0.00043192064771653505, not admitted. No passer cleared 0.611%/day.
Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.
Cloud log `research/evidence/_tvachwiqrr_screen_run.log` left uncommitted. Probe `lib/a6research/scripts/_probe_tvachwiqrr.py` left uncommitted. Probe log `research/evidence/_tvachwiqrr_probe_run.log` left uncommitted. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_half_window_iqr_ratio_htf_2026_12_12/`.
Cloud screen SHA `39071d02d70ffbf04df73336057f10204ba19af6`. The cloud screen is not the seal. The local desk seal is the seal.

Runner next family, not opened：`tick-volume-abs-change-half-window-mad-ratio-htf`. Half-window MAD ratio stays unopened. Do not open a class after IQR-ratio. Floor-isolation, order, half-window min ratio, half-window median ratio, half-window max ratio, half-window size ratio, #1128, and pop stay held.
Do not merge #1198, #1196, #1194, #1192, or any earlier PR.

## Local screen
Local desk seal on DESKTOP-PKSLKH3. Cloud screen is not the seal.
Identity recheck cleared before the screen. Geometry assert GEOM_OK. Live rolling half-window IQR ratio matches the frozen later-half IQR over earlier-half IQR rebuild, maxdiff 0. Sealed #1198 min-ratio, sealed #1196 median-ratio, sealed #1194 max-ratio, sealed #1192 size-ratio, late-share, peak-lag, post-peak-share, and isolation rebuilds match those sealed modules, maxdiff 0. Live level differs from sealed #1198 min-ratio, sealed #1196 median-ratio, sealed #1194 max-ratio, sealed #1192 size-ratio, late-share, time-centroid, post-peak-share, median-gap, median-time, peak-lag, and isolation. Strategy calls `compute_tvachwiqrr_z_level(bars, look)`. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782. Floor 1.28. LOOK_H1=24. LOOK_H4=12.

Local screen H1 resample min_children=4. Seed 1200. EURUSD H1 bars 8344, matching the local min_children=4 resample. EURUSD n=8297, median ≈1.275455, std ≈0.599826, IQR ≈0.547125, near-median ≈0.017717, mean level ≈1.405880. XAUUSD H1 bars 8341. XAUUSD n=8294, median ≈1.252235, std ≈0.558427, IQR ≈0.559020, near-median ≈0.018206, mean level ≈1.377635. Nearly constant did not fire. H4 finite n: EURUSD 2137, XAUUSD 2232. Cloud identity figures used min_children=8 and are not the desk seal. Local min_children=8 reprint matched the cloud identity figures: EURUSD n=8295 median ≈1.275172, XAUUSD n=8285 median ≈1.249701, versus sealed #1198 Spearman ≈0.083869 / 0.075525, versus sealed #1196 ≈0.517258 / 0.604177, versus sealed #1194 ≈0.687693 / 0.650616, versus sealed #1192 ≈0.754273 / 0.785481.

Hold if |Spearman| ≥0.995 or pair inversion ≤0.01 or ≥0.99, or a near-perfect inverse, complement, nearly constant level, or sealed size-form hold. NAMED_HOLDS []. NEIGHBOR_HOLDS []. SEALED_SIZE_HOLDS []. SCREEN_OK True.
- Local H1 versus sealed #1198 min-ratio Spearman ≈0.084537 / 0.073988, inversion ≈0.469500 / 0.473450, maxdiff ≈44.396769 / 45.113259.
- Versus sealed #1196 median-ratio ≈0.517918 / 0.607098, inversion ≈0.320150 / 0.285250, maxdiff ≈4.204663 / 3.921314.
- Versus sealed #1194 max-ratio ≈0.687248 / 0.651189, inversion ≈0.249700 / 0.263650, maxdiff ≈11.465562 / 7.191953.
- Versus sealed #1192 size-ratio ≈0.754605 / 0.786356, inversion ≈0.220900 / 0.203050, maxdiff ≈3.066240 / 2.195178.
- Versus sealed #1144 late-share ≈0.620452 / 0.699799, inversion ≈0.272900 / 0.241100. Versus held early-share ≈−0.620452 / −0.699799, inversion ≈0.727100 / 0.758900. Not a near-perfect inverse.
- Versus sealed #1175 time-centroid ≈0.608493 / 0.690067, inversion ≈0.280050 / 0.244800. Versus sealed #1146 median-time ≈0.587101 / 0.654448.
- Versus sealed #1190 post-peak-share ≈−0.206571 / −0.297113, inversion ≈0.571950 / 0.604400. Versus sealed #1142 peak-lag ≈0.386697 / 0.472418.
- Versus sealed #1188 isolation ≈0.192336 / −0.010997. Versus sealed #1186 contrast ≈0.401620 / 0.319297. Versus sealed #1184 margin ≈0.151787 / 0.119906. Versus sealed #1181 switch ≈−0.043372 / −0.104473. Versus sealed #1179 sign ≈0.257324 / 0.278469. Versus sealed #1177 separation ≈−0.002449 / −0.020450. Versus held #1178 order ≈0.281389 / 0.371822, inversion ≈0.407189 / 0.372073.
- Versus sealed trough-lag ≈−0.054941 / −0.073471. Versus sealed last-to-mean ≈0.484163 / 0.556451. Versus held pop share ≈−0.039190 / −0.031781. Versus held volume late-share #1082 ≈0.568470 / 0.641059. Closest sealed size form besides the four sealed half-window ratios was median-gap ≈0.607022 / 0.621365, inversion ≈0.282300 / 0.276150.
- Half-window MAD ratio was not rebuilt and stays unopened.

Complements stayed inside the gates. The monotonic rescale hold did not fire.

Local prescreen hits **1／6**. EURUSD H1 Fail n_is=116 e_is=−0.0009；Clear n_is=30 e_is=+0.0718；Both n_is=123 e_is=+0.0038. XAUUSD H1 Fail n_is=106 e_is=−0.1465；Clear n_is=35 e_is=−0.0161；Both n_is=114 e_is=−0.1332. The standing hit rule fired on `EURUSD-TVACHWIQRRHTF-H1-TvacHwiqrrBoth-L24-M2-R48-TS48` because n_is≥50 and e_is>0, so the full 24 opened. EURUSD H1 Clear has e_is>0 but n_is=30, below the count gate. The local cell counts matched the cloud prescreen figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status：`THICK_EDGE_TVACHWIQRRHTF_ZERO_FAMILY_EXHAUSTED` **0／24**. Declared 24. Best nonpass proxy ≈**0.0432%/day** on `GBPUSD-TVACHWIQRRHTF-H1-TvacHwiqrrClear-L24-M2-R48-TS48`, n_is=28, e_is=−0.2573, e_oos=+0.4704, proxy 0.00043192064771653505, not admitted. The hard screen rejected that cell for n_is=28, e_is≤0, and IS≪OOS. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_tvachwiqrr_seal_run.log`. Local recheck log `research/evidence/_tvachwiqrr_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_half_window_iqr_ratio_htf_2026_12_12/`. Local screen finished 2026-12-12 21:14 HKT.

Runner next family, not opened：`tick-volume-abs-change-half-window-mad-ratio-htf`. Half-window MAD ratio stays unopened. Floor-isolation, order, half-window min ratio, half-window median ratio, half-window max ratio, half-window size ratio, #1128, and pop stay held.
Local seal commit 4074a67814aca5ffc8bd68ab7b312084faebaa63. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal. Half-window MAD ratio stays unopened.
Do not merge #1200, #1199, #1198, #1196, #1194, #1192, or any earlier PR.
