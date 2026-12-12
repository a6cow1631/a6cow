# tick-volume-abs-change-half-window-std-ratio-htf — Track 1 TVACHWSTDR

整理時間：2026-12-12 21:29（香港時間 UTC+8）  
Worker：cloud agent · Exness M5 cache  
Branch：`cursor/tick-volume-abs-change-half-window-std-ratio-htf-3a4a`  
Cloud screen：PRESCREEN_FAIL 0／6. Full 24 not opened.  
Cloud screen SHA `05374e2ad41fe0d03bc399e0491bdfd47887deca`. Cloud screen is not the seal. Hand this tip for the local desk seal on DESKTOP-PKSLKH3.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Geometry is not a daily rate.

## Upstream
- #1202 TVACHWMADR：local seal ZERO_FAMILY_EXHAUSTED 0／24. Accepted head `8c2b7b16081f5a85606d21ad4e8c6162e4f85c81`
- Seal SHA `4bae1d493f7fe6d9c57870e14e0b81f47f20f7ec`
- This tip is built from the #1202 head. Merge-base equals that accepted head.
- Held #1178 is not a base. Floor-isolation and order stay held. Half-window MAD ratio, IQR ratio, min ratio, median ratio, max ratio, and size ratio were not reopened.
- The peak-trough family stays closed. Twenty-first-diff and later differences stay closed.
- Pop stays held. #1128 stays held.
- Size-skew, kurtosis, and other higher moments stay closed.
- Run and sign-run features stay closed.
- The accepted #1202 runner still names `tick-volume-abs-change-half-window-std-ratio-htf`. Identity, geometry, and neighbor gates cleared, so this class opened.
- Half-window std ratio is the later-half population standard deviation of absolute tick-volume changes divided by the earlier-half population standard deviation. Std uses `ddof=0`. The split uses the sealed late-share midpoint. A non-positive earlier-half std scores 0. Level is the rolling mean. Floor 1.24, near the EURUSD median ≈1.2435. It is not sealed #1202 MAD-ratio, not sealed #1200 IQR-ratio, not sealed #1198 min-ratio, not sealed #1196 median-ratio, not sealed #1194 max-ratio, and not sealed #1192 size-ratio. Cloud H1 Spearman versus sealed #1202 ≈0.6420 / 0.6195. Inversion ≈0.2702 / 0.2789. Versus sealed #1194 max-ratio ≈0.9837 / 0.9807. Inversion ≈0.0526 / 0.0585. Versus sealed #1192 ≈0.8764 / 0.8811. Inversion ≈0.1484 / 0.1482. Versus sealed #1200 ≈0.7550 / 0.7248. Inversion ≈0.2172 / 0.2317. Versus sealed #1196 ≈0.4911 / 0.5094. Inversion ≈0.3290 / 0.3221. Versus sealed #1198 ≈0.1251 / 0.0772. Inversion ≈0.4586 / 0.4743. The monotonic rescale hold did not fire. |Spearman| stayed below 0.995. Pair inversion stayed above 0.01.
- Size-form Spearman versus sealed crackle, snap, jerk, accel, max-share, median-gap, size dispersion, size skew, last-to-mean, and the six sealed half-window ratios stayed below 0.995. Closest sealed size form besides those six half-window ratios was sealed median-gap ≈0.6904 / 0.6792.

## Mechanism
- Live series：sign(window close displacement) × half-window std ratio.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Split the finite look-window absolute changes at `len // 2`, the sealed late-share midpoint. Half-window std ratio is the later-half population std divided by the earlier-half population std. Std is `np.std(x, ddof=0)`. Requires `len(vals) >= 4` and each half at least 2.
- Sealed #1192 is the later-half mean divided by the earlier-half mean. Sealed #1194 is the later-half peak divided by the earlier-half peak. Sealed #1196 is the later-half median divided by the earlier-half median. Sealed #1198 is the later-half trough divided by the earlier-half trough. Sealed #1200 is the later-half IQR divided by the earlier-half IQR. Sealed #1202 is the later-half MAD divided by the earlier-half MAD. The std ratio is not a rescale of those series on this line.
- Level is the rolling mean of that ratio. Floor 1.24.
- `compute_tvachwstdr_z_level` takes that ratio and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD, at min_children=8 and at screen min_children=4. Geometry assert GEOM_OK. Modes TvacHwstdrFail / TvacHwstdrClear / TvacHwstdrBoth.
- H1 look=24 is finite. H4 look=12 is also finite for this class.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud H1 probe min_children=8.
- EURUSD H1：n=8295, median ≈1.2435, std ≈1.2699, IQR ≈0.6928, near-median share ≈0.017. Not nearly constant. p10 ≈0.8496, p90 ≈2.7152.
- XAUUSD H1：n=8285, median ≈1.2225, std ≈1.1068, IQR ≈0.5784, near-median share ≈0.020. Not nearly constant. p10 ≈0.8230, p90 ≈2.1835.
- Probe versus generated maxdiff 0 on both books at min_children=8 and at screen min_children=4. Sealed #1202 MAD-ratio rebuild maxdiff 0. Sealed #1200 IQR-ratio rebuild maxdiff 0. Sealed #1198 min-ratio rebuild maxdiff 0. Sealed #1196 median-ratio rebuild maxdiff 0. Sealed #1194 max-ratio rebuild maxdiff 0. Sealed #1192 size-ratio rebuild maxdiff 0. Live level differs from those sealed series, maxdiff ≈13.50 / 9.76 versus MAD-ratio, ≈12.29 / 8.78 versus IQR-ratio, ≈44.67 / 45.27 versus min-ratio, ≈13.70 / 10.44 versus median-ratio, ≈1.42 / 1.76 versus max-ratio, and ≈10.29 / 7.84 versus size-ratio. H4 look=12 is finite, EURUSD n=2137, XAUUSD n=2232.

## Neighbor gates
Cloud H1 Spearman, min_children=8. Hold if nearly constant, monotonic rescale Spearman ≥0.995 with pair inversion ≤0.01, |Spearman| ≥0.995, near-perfect inverse, or near complement. The hold did not fire against sealed #1202 MAD-ratio, sealed #1200 IQR-ratio, sealed #1198 min-ratio, sealed #1196 median-ratio, sealed #1194 max-ratio, sealed #1192 size-ratio, sealed #1144 late-share, sealed #1175 time-centroid, sealed #1146 median-time, sealed #1142 peak-lag, sealed #1190 post-peak-share, sealed #1188 isolation, sealed #1186 contrast, sealed #1184 margin, sealed #1181 switch, sealed #1179 sign, sealed #1177 separation, or held #1178 order.
- sealed #1202 MAD-ratio ≈0.6420 / 0.6195, inversion ≈0.2702 / 0.2789
- sealed #1200 IQR-ratio ≈0.7550 / 0.7248, inversion ≈0.2172 / 0.2317
- sealed #1198 min-ratio ≈0.1251 / 0.0772, inversion ≈0.4586 / 0.4743
- sealed #1196 median-ratio ≈0.4911 / 0.5094, inversion ≈0.3290 / 0.3221
- sealed #1194 max-ratio ≈0.9837 / 0.9807, inversion ≈0.0526 / 0.0585
- sealed #1192 size-ratio ≈0.8764 / 0.8811, inversion ≈0.1484 / 0.1482
- sealed #1144 late-share ≈0.6609 / 0.7250, inversion ≈0.2559 / 0.2283
- held early-share ≈−0.6609 / −0.7250, inversion ≈0.7441 / 0.7717. Not a near-perfect inverse.
- sealed #1175 time-centroid ≈0.6538 / 0.7171, inversion ≈0.2574 / 0.2311
- sealed #1146 median-time ≈0.6369 / 0.7131, inversion ≈0.2633 / 0.2312
- sealed #1142 peak-lag ≈0.5083 / 0.5939, inversion ≈0.3228 / 0.2891
- sealed #1190 post-peak-share ≈−0.3449 / −0.4366, inversion ≈0.6162 / 0.6497
- sealed #1143 trough-lag ≈−0.1327 / −0.0797
- sealed last-to-mean ≈0.5208 / 0.6057
- sealed #1188 isolation ≈0.3250 / 0.1660
- sealed #1186 contrast ≈0.5550 / 0.4368
- sealed #1184 margin ≈0.2562 / 0.1928
- sealed #1181 switch ≈−0.0088 / −0.1097
- sealed #1179 sign ≈0.3535 / 0.3415
- sealed #1177 separation ≈−0.0141 / −0.0073
- held #1178 order ≈0.4300 / 0.4614
- held pop share ≈−0.0996 / −0.0689
- held volume late-share #1082 ≈0.6022 / 0.6543
- sealed max-share ≈0.5796 / 0.4547
- sealed median-gap ≈0.6904 / 0.6792
- sealed size dispersion ≈0.5685 / 0.4564
- sealed size skew ≈0.5830 / 0.4579
- sealed crackle size ≈0.1143 / 0.0742
- sealed snap size ≈0.1108 / 0.0729
- sealed jerk size ≈0.1231 / 0.0852
- sealed accel size ≈0.1152 / 0.1020

SHARE_HOLD false. NAMED_HOLD false. SEALED_SIZE_HOLD false. ABS_IDENTITY_HOLD false. STD_RATIO_HOLD false. SURVIVOR. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series. The closest named neighbor is sealed #1194 max-ratio at Spearman ≈0.9837 / 0.9807. That stays below the 0.995 hold gate, and the pair inversion ≈0.0526 / 0.0585 stays above 0.01.

Screen resample min_children=4 reprint, not the identity gate: versus sealed #1202 ≈0.6417 / 0.6199. Versus sealed #1200 ≈0.7547 / 0.7255. Versus sealed #1198 ≈0.1254 / 0.0759. Versus sealed #1196 ≈0.4915 / 0.5129. Versus sealed #1194 ≈0.9836 / 0.9808. Versus sealed #1192 ≈0.8765 / 0.8824. Holds still did not fire. EURUSD screen median ≈1.2433. XAUUSD screen median ≈1.2249.

## Cloud screen
Cloud screen is not the seal. Source `local_npz_cache_force_fetch_false`.
Cloud prescreen hits 0/6. EURUSD H1 Fail n_is=121 e_is=−0.0229；Clear n_is=32 e_is=−0.4910；Both n_is=131 e_is=−0.0829. XAUUSD H1 Fail n_is=112 e_is=−0.1045；Clear n_is=37 e_is=−0.1087；Both n_is=121 e_is=−0.0740. No cell has n_is≥50 and e_is>0, so the full 24 stayed closed.
`THICK_EDGE_TVACHWSTDRHTF_PRESCREEN_FAIL`. Pass 0/6. Declared 24 stayed closed.
Best nonpass proxy ≈0.0717%/day on `XAUUSD-TVACHWSTDRHTF-H1-TvacHwstdrBoth-L24-M2-R48-TS48`, n_is=121, e_is=−0.0740, e_oos=+0.2406, proxy 0.000717434989744783, not admitted. No passer cleared 0.611%/day.
Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.
Cloud log `research/evidence/_tvachwsdr_screen_run.log` left uncommitted. Probe `lib/a6research/scripts/_probe_tvachwsdr.py` left uncommitted. Probe log `research/evidence/_tvachwsdr_probe_run.log` left uncommitted. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_half_window_std_ratio_htf_2026_12_12/`.
Cloud screen SHA `05374e2ad41fe0d03bc399e0491bdfd47887deca`. The cloud screen is not the seal. The local desk seal is the seal.

Runner next family, not opened：`tick-volume-abs-change-half-window-range-ratio-htf`. Half-window range ratio stays unopened. Do not open a class after std-ratio. Floor-isolation, order, half-window MAD ratio, half-window IQR ratio, half-window min ratio, half-window median ratio, half-window max ratio, half-window size ratio, #1128, and pop stay held.
Do not merge #1202, #1200, #1198, #1196, #1194, #1192, or any earlier PR.
