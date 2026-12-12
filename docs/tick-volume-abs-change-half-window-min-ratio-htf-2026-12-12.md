# tick-volume-abs-change-half-window-min-ratio-htf — Track 1 TVACHWMINR

整理時間：2026-12-12 21:05（香港時間 UTC+8）  
Worker：local desk seal DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-half-window-min-ratio-htf-3a4a`  
Local screen：ZERO_FAMILY_EXHAUSTED 0／24 after prescreen 1／6.  
Cloud screen SHA `17a32c043deda338cfb27ba85afc9db4dc6d6ab8`. Cloud screen is not the seal.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not a seal. The local desk ran the screen and the seal. Geometry is not a daily rate.

## Upstream
- #1196 TVACHWMDR：local seal PRESCREEN_FAIL 0／6. Accepted head `7cef5d08689c5c4c3b1467107de44e1db276fade`
- Seal SHA `e2a0d5e8e23f5cc8cd977173a4d67dcf0000559e`
- This tip is built from the #1196 head. Merge-base equals that accepted head.
- Held #1178 is not a base. Floor-isolation and order stay held. Half-window median ratio, half-window max ratio, and half-window size ratio were not reopened.
- The peak-trough family stays closed. Twenty-first-diff and later differences stay closed.
- Pop stays held. #1128 stays held.
- Size-skew, kurtosis, and other higher moments stay closed.
- Run and sign-run features stay closed.
- The accepted #1196 runner still names `tick-volume-abs-change-half-window-min-ratio-htf`. Identity, geometry, and neighbor gates cleared, so this class opened.
- Half-window min ratio is the later-half trough absolute tick-volume change divided by the earlier-half trough. The split uses the sealed late-share midpoint. A non-positive earlier-half trough scores 0. Level is the rolling mean. Floor 1.81, near the EURUSD median ≈1.806. It is not sealed #1196 median-ratio, not sealed #1194 max-ratio, and not sealed #1192 size-ratio. Cloud H1 Spearman versus sealed #1196 ≈0.2234 / 0.2483. Inversion ≈0.4249 / 0.4158. Versus sealed #1194 ≈0.1559 / 0.1030. Inversion ≈0.4482 / 0.4659. Versus sealed #1192 ≈0.2556 / 0.2220. Inversion ≈0.4145 / 0.4252. The monotonic rescale hold did not fire.
- Size-form Spearman versus sealed crackle, snap, jerk, accel, max-share, median-gap, size dispersion, size skew, and last-to-mean stayed below 0.995. Closest sealed size form besides the three sealed half-window ratios was sealed median-gap ≈0.1703 / 0.1407.

## Mechanism
- Live series：sign(window close displacement) × half-window min ratio.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Split the finite look-window absolute changes at `len // 2`, the sealed late-share midpoint. Half-window min ratio is the later-half trough divided by the earlier-half trough.
- Sealed #1192 is the later-half mean divided by the earlier-half mean. Sealed #1194 is the later-half peak divided by the earlier-half peak. Sealed #1196 is the later-half median divided by the earlier-half median. The min ratio is not a rescale of those series on this line.
- Level is the rolling mean of that ratio. Floor 1.81.
- `compute_tvachwminr_z_level` takes that ratio and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD. Geometry assert GEOM_OK. Modes TvacHwminrFail / TvacHwminrClear / TvacHwminrBoth.
- H1 look=24 is finite. H4 look=12 is also finite for this class.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud H1 probe min_children=8.
- EURUSD H1：n=8295, median ≈1.8065, std ≈4.2041, IQR ≈1.9636, near-median share ≈0.007. Not nearly constant. p10 ≈0.7707, p90 ≈5.8333.
- XAUUSD H1：n=8285, median ≈1.9306, std ≈5.6318, IQR ≈2.5648, near-median share ≈0.004. Not nearly constant. p10 ≈0.7944, p90 ≈7.7410.
- Probe versus generated maxdiff 0 on both books at min_children=8. Sealed #1196 median-ratio rebuild maxdiff 0. Sealed #1194 max-ratio rebuild maxdiff 0. Sealed #1192 size-ratio rebuild maxdiff 0. Live level differs from those sealed series, maxdiff ≈44.58 / 45.10 versus median-ratio, ≈44.64 / 45.24 versus max-ratio, and ≈44.58 / 45.28 versus size-ratio. H4 look=12 is finite, EURUSD n=2137, XAUUSD n=2232.

## Neighbor gates
Cloud H1 Spearman, min_children=8. Hold if nearly constant, monotonic rescale Spearman ≥0.995 with pair inversion ≤0.01, |Spearman| ≥0.995, near-perfect inverse, or near complement. The hold did not fire against sealed #1196 median-ratio, sealed #1194 max-ratio, sealed #1192 size-ratio, sealed #1144 late-share, sealed #1175 time-centroid, sealed #1146 median-time, sealed #1142 peak-lag, sealed #1190 post-peak-share, sealed #1188 isolation, sealed #1186 contrast, sealed #1184 margin, sealed #1181 switch, sealed #1179 sign, sealed #1177 separation, or held #1178 order.
- sealed #1196 median-ratio ≈0.2234 / 0.2483, inversion ≈0.4249 / 0.4158
- sealed #1194 max-ratio ≈0.1559 / 0.1030, inversion ≈0.4482 / 0.4659
- sealed #1192 size-ratio ≈0.2556 / 0.2220, inversion ≈0.4145 / 0.4252
- sealed #1144 late-share ≈0.2342 / 0.2120, inversion ≈0.4213 / 0.4288
- held early-share ≈−0.2342 / −0.2120, inversion ≈0.5787 / 0.5712. Not a near-perfect inverse.
- sealed #1175 time-centroid ≈0.2314 / 0.2031, inversion ≈0.4222 / 0.4316
- sealed #1146 median-time ≈0.2076 / 0.1826, inversion ≈0.4299 / 0.4380
- sealed #1142 peak-lag ≈0.1029 / 0.1237, inversion ≈0.4654 / 0.4589
- sealed #1190 post-peak-share ≈−0.0373 / −0.1005, inversion ≈0.5124 / 0.5333
- sealed #1143 trough-lag ≈−0.4468 / −0.4649
- sealed last-to-mean ≈0.1925 / 0.1439
- sealed #1188 isolation ≈0.0361 / −0.0456
- sealed #1186 contrast ≈0.0269 / 0.0057
- sealed #1184 margin ≈0.3347 / 0.4411
- sealed #1181 switch ≈−0.0402 / −0.0692
- sealed #1179 sign ≈0.3370 / 0.3101
- sealed #1177 separation ≈0.0551 / 0.0276
- held #1178 order ≈0.3794 / 0.3992
- held pop share ≈−0.0576 / −0.0070
- held volume late-share #1082 ≈0.1962 / 0.1542
- sealed max-share ≈0.0724 / 0.0214
- sealed median-gap ≈0.1703 / 0.1407
- sealed size dispersion ≈0.0803 / 0.0543
- sealed size skew ≈0.0522 / 0.0085
- sealed crackle size ≈0.0068 / −0.0542
- sealed snap size ≈0.0099 / −0.0605
- sealed jerk size ≈0.0049 / −0.0590
- sealed accel size ≈−0.0060 / −0.0593

SHARE_HOLD false. NAMED_HOLD false. SEALED_SIZE_HOLD false. ABS_IDENTITY_HOLD false. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.

## Cloud screen
Cloud screen is not the seal. Source `local_npz_cache_force_fetch_false`.
Cloud prescreen hits 1/6. EURUSD H1 Fail n_is=97 e_is=−0.2274；Clear n_is=45 e_is=−0.4058；Both n_is=108 e_is=−0.2411. XAUUSD H1 Fail n_is=101 e_is=−0.0812；Clear n_is=36 e_is=+0.2173；Both n_is=109 e_is=+0.0404. The standing hit rule fired on `XAUUSD-TVACHWMINRHTF-H1-TvacHwminrBoth-L24-M2-R48-TS48` because n_is≥50 and e_is>0, so the full 24 opened.
`THICK_EDGE_TVACHWMINRHTF_ZERO_FAMILY_EXHAUSTED`. Pass 0/24.
Best nonpass proxy ≈0.0057%/day on `GBPUSD-TVACHWMINRHTF-H1-TvacHwminrFail-L24-M2-R48-TS48`, n_is=98, e_is=−0.1432, e_oos=+0.0184, proxy 0.00005731576229346474, not admitted. No passer cleared 0.611%/day.
Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.
Cloud log `research/evidence/_tvachwminr_prescreen_run.log` left uncommitted. Probe `lib/a6research/scripts/_probe_tvachwminr.py` left uncommitted. Probe log `research/evidence/_tvachwminr_probe_run.log` left uncommitted. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_half_window_min_ratio_htf_2026_12_12/`.
The cloud screen is not the seal. The local desk seal is the seal.

## Local screen
Local desk seal on DESKTOP-PKSLKH3. Cloud screen is not the seal.
Identity recheck cleared before the screen. Geometry assert GEOM_OK. Live rolling half-window min ratio matches the frozen later-half trough over earlier-half trough rebuild, maxdiff 0. Sealed #1196 median-ratio, sealed #1194 max-ratio, sealed #1192 size-ratio, late-share, peak-lag, post-peak-share, and isolation rebuilds match those sealed modules, maxdiff 0. Live level differs from sealed #1196 median-ratio, sealed #1194 max-ratio, sealed #1192 size-ratio, late-share, time-centroid, post-peak-share, median-gap, median-time, peak-lag, and isolation. Strategy calls `compute_tvachwminr_z_level(bars, look)`. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782. Floor 1.81. LOOK_H1=24. LOOK_H4=12.

Local screen H1 resample min_children=4. Seed 1198. EURUSD H1 bars 8344, matching the local min_children=4 resample. EURUSD n=8297, median ≈1.806458, std ≈4.215880, IQR ≈1.963287, near-median ≈0.007473, mean level ≈2.968938. XAUUSD H1 bars 8341. XAUUSD n=8294, median ≈1.928383, std ≈5.629862, IQR ≈2.565523, near-median ≈0.004340, mean level ≈3.768210. Nearly constant did not fire. H4 finite n: EURUSD 2137, XAUUSD 2232. Cloud identity figures used min_children=8 and are not the desk seal. Local min_children=8 reprint matched the cloud identity figures: EURUSD n=8295 median ≈1.806458, XAUUSD n=8285 median ≈1.930580, versus sealed #1196 Spearman ≈0.223397 / 0.248329, versus sealed #1194 ≈0.155867 / 0.103014, versus sealed #1192 ≈0.255584 / 0.222003.

Hold if |Spearman| ≥0.995 or pair inversion ≤0.01 or ≥0.99, or a near-perfect inverse, complement, nearly constant level, or sealed size-form hold. NAMED_HOLDS []. NEIGHBOR_HOLDS []. SEALED_SIZE_HOLDS []. SCREEN_OK True.
- Local H1 versus sealed #1196 median-ratio Spearman ≈0.223071 / 0.247036, inversion ≈0.426250 / 0.416050, maxdiff ≈44.578883 / 45.096900.
- Versus sealed #1194 max-ratio ≈0.156272 / 0.101933, inversion ≈0.448000 / 0.469100, maxdiff ≈44.635907 / 45.242927.
- Versus sealed #1192 size-ratio ≈0.255509 / 0.220958, inversion ≈0.416500 / 0.428050, maxdiff ≈44.578172 / 45.284539.
- Versus sealed #1144 late-share ≈0.233996 / 0.210712, inversion ≈0.417650 / 0.427300. Versus held early-share ≈−0.233996 / −0.210712, inversion ≈0.582350 / 0.572700. Not a near-perfect inverse.
- Versus sealed #1175 time-centroid ≈0.231274 / 0.201752, inversion ≈0.417650 / 0.430250. Versus sealed #1146 median-time ≈0.207173 / 0.181052.
- Versus sealed #1190 post-peak-share ≈−0.037238 / −0.100399, inversion ≈0.509750 / 0.530450. Versus sealed #1142 peak-lag ≈0.102800 / 0.122980.
- Versus sealed #1188 isolation ≈0.037087 / −0.045216. Versus sealed #1186 contrast ≈0.027394 / 0.004904. Versus sealed #1184 margin ≈0.335035 / 0.440210. Versus sealed #1181 switch ≈−0.035380 / −0.071292. Versus sealed #1179 sign ≈0.336847 / 0.309496. Versus sealed #1177 separation ≈0.055283 / 0.028052. Versus held #1178 order ≈0.379174 / 0.398491, inversion ≈0.364137 / 0.362012.
- Versus sealed trough-lag ≈−0.446574 / −0.464434. Versus sealed last-to-mean ≈0.192445 / 0.143248. Versus held pop share ≈−0.057024 / −0.003510. Versus held volume late-share #1082 ≈0.197254 / 0.150623. Closest sealed size form besides the three sealed half-window ratios was median-gap ≈0.170538 / 0.141413, inversion ≈0.439950 / 0.457050.
- Unopened half-window IQR ratio was recorded only: Spearman ≈0.084537 / 0.073988, inversion ≈0.468900 / 0.477550. It was not a hold and was not opened. The local reprint used later-half interquartile range over earlier-half interquartile range, scoring 0 when the earlier-half interquartile range is non-positive.

Complements stayed inside the gates. The monotonic rescale hold did not fire.

Local prescreen hits **1／6**. EURUSD H1 Fail n_is=97 e_is=−0.2274；Clear n_is=45 e_is=−0.4058；Both n_is=108 e_is=−0.2411. XAUUSD H1 Fail n_is=101 e_is=−0.0812；Clear n_is=36 e_is=+0.2173；Both n_is=109 e_is=+0.0404. The standing hit rule fired on `XAUUSD-TVACHWMINRHTF-H1-TvacHwminrBoth-L24-M2-R48-TS48` because n_is≥50 and e_is>0, so the full 24 opened. The local cell counts matched the cloud prescreen figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status：`THICK_EDGE_TVACHWMINRHTF_ZERO_FAMILY_EXHAUSTED` **0／24**. Declared 24. Best nonpass proxy ≈**0.0057%/day** on `GBPUSD-TVACHWMINRHTF-H1-TvacHwminrFail-L24-M2-R48-TS48`, n_is=98, e_is=−0.1432, e_oos=+0.0184, proxy 0.00005731576229346474, not admitted. The hard screen rejected that cell for n_is=98, e_is≤0, and IS≪OOS. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_tvachwminr_seal_run.log`. Local recheck log `research/evidence/_tvachwminr_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_half_window_min_ratio_htf_2026_12_12/`. Local screen finished 2026-12-12 21:05 HKT.

Runner next family, not opened：`tick-volume-abs-change-half-window-iqr-ratio-htf`. Half-window IQR ratio stays unopened. Floor-isolation, order, half-window median ratio, half-window max ratio, half-window size ratio, #1128, and pop stay held.
Local seal commit 9aa4a2d22ea79b940b8cdce385e4154da96534f7. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal. Half-window IQR ratio stays unopened.
Do not merge #1198, #1196, #1194, #1192, or any earlier PR.
