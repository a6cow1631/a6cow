# tick-volume-abs-change-half-window-median-ratio-htf — Track 1 TVACHWMDR

整理時間：2026-12-12 20:45（香港時間 UTC+8）  
Worker：cloud screen · Exness M5  
Branch：`cursor/tick-volume-abs-change-half-window-median-ratio-htf-3a4a`  
Cloud screen：PRESCREEN_FAIL 0／6. Full 24 stayed closed.  
Cloud screen SHA `d669875f64fa321a17664621c8bfa54e31aada0f`. Cloud screen is not the seal.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not a seal. Local desk seal on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## Upstream
- #1194 TVACHWMR：local seal PRESCREEN_FAIL 0／6. Accepted head `108604bb61b3d4bf085a11408e5c078d07f39144`
- Seal SHA `0b5d4c140d73c9e2b7ede9de0a35ccb2cb426cb5`
- This tip is built from the #1194 head. Merge-base equals that accepted head.
- Held #1178 is not a base. Floor-isolation and order stay held. Half-window max ratio and half-window size ratio were not reopened.
- The peak-trough family stays closed. Twenty-first-diff and later differences stay closed.
- Pop stays held. #1128 stays held.
- Size-skew, kurtosis, and other higher moments stay closed.
- Run and sign-run features stay closed.
- The accepted #1194 runner still names `tick-volume-abs-change-half-window-median-ratio-htf`. Identity, geometry, and neighbor gates cleared, so this class opened.
- Half-window median ratio is the later-half median absolute tick-volume change divided by the earlier-half median. The split uses the sealed late-share midpoint. A non-positive earlier-half median scores 0. Level is the rolling mean. Floor 1.18, near the EURUSD median ≈1.177. It is not sealed #1194 max-ratio and not sealed #1192 size-ratio. Cloud H1 Spearman versus sealed #1194 ≈0.5208 / 0.5214. Inversion ≈0.3175 / 0.3172. Versus sealed #1192 ≈0.7751 / 0.7864. Inversion ≈0.2088 / 0.2019. The monotonic rescale hold did not fire.
- Size-form Spearman versus sealed crackle, snap, jerk, accel, max-share, median-gap, size dispersion, size skew, and last-to-mean stayed below 0.995. Closest sealed size form besides the two sealed half-window ratios was sealed median-gap ≈0.5699 / 0.5724.

## Mechanism
- Live series：sign(window close displacement) × half-window median ratio.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Split the finite look-window absolute changes at `len // 2`, the sealed late-share midpoint. Half-window median ratio is the later-half median divided by the earlier-half median.
- Sealed #1192 is the later-half mean divided by the earlier-half mean. Sealed #1194 is the later-half peak divided by the earlier-half peak. The median ratio is not a rescale of either series on this line.
- Level is the rolling mean of that ratio. Floor 1.18.
- `compute_tvachwmdr_z_level` takes that ratio and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD. Geometry assert GEOM_OK. Modes TvacHwmdrFail / TvacHwmdrClear / TvacHwmdrBoth.
- H1 look=24 is finite. H4 look=12 is also finite for this class.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud H1 probe min_children=8.
- EURUSD H1：n=8295, median ≈1.1774, std ≈0.3939, IQR ≈0.4289, near-median share ≈0.026. Not nearly constant. p10 ≈0.8665, p90 ≈1.7672.
- XAUUSD H1：n=8285, median ≈1.1696, std ≈0.4095, IQR ≈0.4259, near-median share ≈0.031. Not nearly constant. p10 ≈0.8566, p90 ≈1.7090.
- Probe versus generated maxdiff 0 on both books at min_children=8. Sealed #1194 max-ratio rebuild maxdiff 0. Sealed #1192 size-ratio rebuild maxdiff 0. H4 look=12 is finite, EURUSD n=2137, XAUUSD n=2232.

## Neighbor gates
Cloud H1 Spearman, min_children=8. Hold if nearly constant, monotonic rescale Spearman ≥0.995 with pair inversion ≤0.01, |Spearman| ≥0.995, near-perfect inverse, or near complement. The hold did not fire against sealed #1194 max-ratio, sealed #1192 size-ratio, sealed #1144 late-share, sealed #1175 time-centroid, sealed #1146 median-time, sealed #1142 peak-lag, sealed #1190 post-peak-share, sealed #1188 isolation, sealed #1186 contrast, sealed #1184 margin, sealed #1181 switch, sealed #1179 sign, sealed #1177 separation, or held #1178 order.
- sealed #1194 max-ratio ≈0.5208 / 0.5214, inversion ≈0.3175 / 0.3172
- sealed #1192 size-ratio ≈0.7751 / 0.7864, inversion ≈0.2088 / 0.2019
- sealed #1144 late-share ≈0.6872 / 0.7051, inversion ≈0.2474 / 0.2383
- held early-share ≈−0.6872 / −0.7051, inversion ≈0.7526 / 0.7617. Not a near-perfect inverse.
- sealed #1175 time-centroid ≈0.6689 / 0.6911, inversion ≈0.2548 / 0.2431
- sealed #1146 median-time ≈0.6074 / 0.6267, inversion ≈0.2790 / 0.2711
- sealed #1142 peak-lag ≈0.3313 / 0.3578, inversion ≈0.3871 / 0.3785
- sealed #1190 post-peak-share ≈−0.1408 / −0.1923, inversion ≈0.5471 / 0.5640
- sealed #1143 trough-lag ≈−0.2156 / −0.2361
- sealed last-to-mean ≈0.5089 / 0.5312
- sealed #1188 isolation ≈0.1451 / 0.0301
- sealed #1186 contrast ≈0.3048 / 0.2476
- sealed #1184 margin ≈0.1789 / 0.1739
- sealed #1181 switch ≈−0.0283 / −0.1249
- sealed #1179 sign ≈0.2980 / 0.2967
- sealed #1177 separation ≈0.1010 / −0.0177
- held #1178 order ≈0.3628 / 0.3955
- held pop share ≈−0.0272 / −0.0426
- held volume late-share #1082 ≈0.6250 / 0.6428
- sealed max-share ≈0.2703 / 0.1867
- sealed median-gap ≈0.5699 / 0.5724
- sealed size dispersion ≈0.3183 / 0.2608
- sealed size skew ≈0.2117 / 0.1311
- sealed crackle size ≈0.1731 / 0.0667
- sealed snap size ≈0.1643 / 0.0641
- sealed jerk size ≈0.1721 / 0.0629
- sealed accel size ≈0.1475 / 0.0659

SHARE_HOLD false. NAMED_HOLD false. SEALED_SIZE_HOLD false. ABS_IDENTITY_HOLD false. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.

## Cloud screen
Cloud screen is not the seal. Source `local_npz_cache_force_fetch_false`.
Cloud prescreen hits 0/6. EURUSD H1 Fail n_is=113 e_is=−0.0567；Clear n_is=34 e_is=−0.4017；Both n_is=118 e_is=−0.1088. XAUUSD H1 Fail n_is=112 e_is=−0.0834；Clear n_is=25 e_is=−0.4246；Both n_is=119 e_is=−0.1362. No cell cleared n_is≥50 and e_is>0. Full 24 stayed closed.
`THICK_EDGE_TVACHWMDRHTF_PRESCREEN_FAIL`. Pass 0/6.  
Cloud screen SHA `d669875f64fa321a17664621c8bfa54e31aada0f`. This SHA is the screen commit, not the seal.
Best nonpass proxy ≈0.0483%/day on `XAUUSD-TVACHWMDRHTF-H1-TvacHwmdrClear-L24-M2-R48-TS48`, n_is=25, e_is=−0.4246, e_oos=+0.5505, proxy 0.000482775730043684, not admitted. No passer cleared 0.611%/day.
Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.
Cloud log `research/evidence/_tvachwmdr_prescreen_run.log` left uncommitted. Probe `lib/a6research/scripts/_probe_tvachwmdr.py` left uncommitted. Probe log `research/evidence/_tvachwmdr_probe_run.log` left uncommitted. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_half_window_median_ratio_htf_2026_12_12/`.
The cloud screen is not the seal. Hand this tip for the local desk seal on DESKTOP-PKSLKH3.

Runner next family, not opened：`tick-volume-abs-change-half-window-min-ratio-htf`. Half-window min ratio was identity-gated only as the following mechanism and stays unopened. Floor-isolation, order, half-window max ratio, half-window size ratio, #1128, and pop stay held.
Do not merge #1194 or any earlier PR.
