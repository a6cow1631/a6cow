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
