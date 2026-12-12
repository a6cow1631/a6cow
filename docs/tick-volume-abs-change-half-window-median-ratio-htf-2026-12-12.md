# tick-volume-abs-change-half-window-median-ratio-htf — Track 1 TVACHWMDR

整理時間：2026-12-12 20:52（香港時間 UTC+8）  
Worker：local desk seal DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-half-window-median-ratio-htf-3a4a`  
Local screen：PRESCREEN_FAIL 0／6. Full 24 stayed closed.  
Cloud screen SHA `d669875f64fa321a17664621c8bfa54e31aada0f`. Cloud screen is not the seal.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not a seal. The local desk ran the screen and the seal. Geometry is not a daily rate.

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
The cloud screen is not the seal. The local desk seal is the seal.

## Local screen
Local desk seal on DESKTOP-PKSLKH3. Cloud screen is not the seal.
Identity recheck cleared before the screen. Geometry assert GEOM_OK. Live rolling half-window median ratio matches the frozen later-half median over earlier-half median rebuild, maxdiff 0. Sealed #1194 max-ratio, sealed #1192 size-ratio, late-share, peak-lag, post-peak-share, and isolation rebuilds match those sealed modules, maxdiff 0. Live level differs from sealed #1194 max-ratio, sealed #1192 size-ratio, late-share, time-centroid, post-peak-share, median-gap, median-time, peak-lag, and isolation. Strategy calls `compute_tvachwmdr_z_level(bars, look)`. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782. Floor 1.18. LOOK_H1=24. LOOK_H4=12.

Local screen H1 resample min_children=4. Seed 1196. EURUSD n=8297, median ≈1.177446, std ≈0.393843, IQR ≈0.428226, near-median ≈0.026275, mean level ≈1.256519. XAUUSD n=8294, median ≈1.168793, std ≈0.408602, IQR ≈0.425002, near-median ≈0.029660, mean level ≈1.254628. Nearly constant did not fire. H4 finite n: EURUSD 2137, XAUUSD 2232. Cloud identity figures used min_children=8 and are not the desk seal. Local min_children=8 reprint matched the cloud identity figures: EURUSD n=8295 median ≈1.177356, XAUUSD n=8285 median ≈1.169591, versus sealed #1194 Spearman ≈0.520805 / 0.521358, versus sealed #1192 ≈0.775086 / 0.786431.

Hold if |Spearman| ≥0.995 or pair inversion ≤0.01 or ≥0.99, or a near-perfect inverse, complement, nearly constant level, or sealed size-form hold. NAMED_HOLDS []. NEIGHBOR_HOLDS []. SEALED_SIZE_HOLDS []. SCREEN_OK True.
- Local H1 versus sealed #1194 max-ratio Spearman ≈0.521216 / 0.524090, inversion ≈0.322050 / 0.315950, maxdiff ≈13.040167 / 8.853808.
- Versus sealed #1192 size-ratio ≈0.775128 / 0.787225, inversion ≈0.209250 / 0.201000, maxdiff ≈3.826156 / 2.827137.
- Versus sealed #1144 late-share ≈0.687287 / 0.705805, inversion ≈0.248750 / 0.236000. Versus held early-share ≈−0.687287 / −0.705805, inversion ≈0.751250 / 0.764000. Not a near-perfect inverse.
- Versus sealed #1175 time-centroid ≈0.668970 / 0.691834, inversion ≈0.256950 / 0.240600. Versus sealed #1146 median-time ≈0.607596 / 0.627970.
- Versus sealed #1190 post-peak-share ≈−0.140006 / −0.193275, inversion ≈0.546100 / 0.559550. Versus sealed #1142 peak-lag ≈0.330313 / 0.359686.
- Versus sealed #1188 isolation ≈0.145033 / 0.031541. Versus sealed #1186 contrast ≈0.305296 / 0.250244. Versus sealed #1184 margin ≈0.178914 / 0.173193. Versus sealed #1181 switch ≈−0.046872 / −0.108046. Versus sealed #1179 sign ≈0.295233 / 0.297207. Versus sealed #1177 separation ≈0.101048 / −0.015915. Versus held #1178 order ≈0.361454 / 0.396740, inversion ≈0.380175 / 0.358901.
- Versus sealed trough-lag ≈−0.214886 / −0.236606. Versus sealed last-to-mean ≈0.508996 / 0.532505. Versus held pop share ≈−0.028120 / −0.043686. Versus held volume late-share #1082 ≈0.626470 / 0.641856. Closest sealed size form besides the two sealed half-window ratios was median-gap ≈0.570059 / 0.575728, inversion ≈0.295900 / 0.296450.
- Unopened half-window min ratio was recorded only: Spearman ≈0.223071 / 0.247036, inversion ≈0.426800 / 0.412750. It was not a hold and was not opened.

Complements stayed inside the gates. The reported #1192 Spearman near 0.78 / 0.79 with inversion near 0.21 stayed inside the standing rescale, inverse, complement, constancy, and size-form rule. The monotonic rescale hold did not fire.

Local prescreen hits **0／6**. EURUSD H1 Fail n_is=113 e_is=−0.0567；Clear n_is=34 e_is=−0.4017；Both n_is=118 e_is=−0.1088. XAUUSD H1 Fail n_is=112 e_is=−0.0834；Clear n_is=25 e_is=−0.4246；Both n_is=119 e_is=−0.1362. No cell cleared n_is≥50 and e_is>0. Full 24 stayed closed. The hard screen rejected the Clear cells for n_is below 50 and for e_is≤0. That hard-screen rejection is separate from the standing hit rule.

Status：`THICK_EDGE_TVACHWMDRHTF_PRESCREEN_FAIL` **0／6**. Declared 24. Best nonpass proxy ≈**0.0483%/day** on `XAUUSD-TVACHWMDRHTF-H1-TvacHwmdrClear-L24-M2-R48-TS48`, n_is=25, e_is=−0.4246, e_oos=+0.5505, proxy 0.000482775730043684, not admitted. The hard screen rejected that cell for n_is=25, e_is≤0, and IS≪OOS. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_tvachwmdr_seal_run.log`. Local recheck log `research/evidence/_tvachwmdr_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_half_window_median_ratio_htf_2026_12_12/`. Local screen finished 2026-12-12 20:52 HKT.

Runner next family, not opened：`tick-volume-abs-change-half-window-min-ratio-htf`. Half-window min ratio stays unopened. Floor-isolation, order, half-window max ratio, half-window size ratio, #1128, and pop stay held.
Local seal commit e2a0d5e8e23f5cc8cd977173a4d67dcf0000559e. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal. Half-window min ratio stays unopened.
Do not merge #1196, #1194, #1192, or any earlier PR.
