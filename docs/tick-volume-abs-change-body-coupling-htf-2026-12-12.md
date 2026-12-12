# tick-volume-abs-change-body-coupling-htf — Track 1 TVACBC

整理時間：2026-12-12 22:38（香港時間 UTC+8）  
Worker：local cache · Exness M5  
Branch：`cursor/tick-volume-abs-change-body-coupling-htf-3a4a`  
Cloud screen：prescreen 1／6, then full 24. `THICK_EDGE_TVACBCHTF_ZERO_FAMILY_EXHAUSTED` 0／24.  
Cloud screen SHA `2a2cbf096e0e6704e4f63c445d1f791c83191b8a`. Cloud screen is not the seal. The local desk seal is the seal.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Geometry is not a daily rate.

## Upstream
- #1211 TVACLVC：local seal PRESCREEN_FAIL 0／6. All six e_is negative. Full 24 stayed closed. Accepted head `a8d92e7d7a12a597fb3326616566771d6ae799e6`
- Seal SHA `fe8c52a1f420686c5d4efac212869af6fbfd4ff8`
- This tip is built from the #1211 head. Merge-base versus that head is `a8d92e7d7a12a597fb3326616566771d6ae799e6`. Merge-base versus accepted #1209 head stayed `c9dab6fc95456d34d4ea9151f04fd579fcd89897`.
- Lag-8 stays held. Lag-9 and later lags stay closed. LOOK_H4 stayed 12. The 4-pair floor stayed. Locked H4 look=12 yields 11 absolute changes, so every lag from 8 upward forms fewer than 4 finite pairs. The lag-memory chain is closed at sealed lag-7.
- Held #1178 is not a base. Floor-isolation and order stay held. Half-window std ratio, MAD ratio, IQR ratio, min ratio, median ratio, max ratio, and size ratio were not reopened. Half-window range ratio stays held.
- The half-window ratio layer is closed. The peak-trough family stays closed. Twenty-first-diff and later differences stay closed.
- Pop stays held. #1128 stays held.
- Size-skew, kurtosis, and other higher moments stay closed.
- Run and sign-run features stay closed.
- The accepted #1211 runner names no next class. This class is `tick-volume-abs-change-body-coupling-htf`. Identity, geometry, and neighbor gates cleared, including live maxdiff versus sealed #1211 level-coupling, sealed range coupling, sealed wick coupling, sealed close-step coupling, sealed lag-7, and the earlier lag memories. This class opened.
- Body coupling is the Pearson of look-window `|Δtv[j]|` with the later-bar body length `|close[j] − open[j]|`, mapped to `(corr+1)/2`. Level is the rolling mean. Floor 0.64, near the EURUSD median ≈0.6430. It is not a lag memory, not sealed #1211 level-coupling, not sealed range coupling, not sealed wick coupling, not sealed close-step coupling, not sealed #1209 lag-7, not sealed #1208 lag-6, not sealed #1206 lag-5, not sealed #1140 lag-4, not sealed #1137 lag-3, not sealed #1136 lag-2, and not sealed change-size lag-1 memory. Cloud H1 Spearman versus sealed #1211 ≈0.5776 / 0.4838. Inversion ≈0.2954 / 0.3329. Versus sealed close-step coupling ≈0.9887 / 0.9875. Inversion ≈0.0290 / 0.0380. Versus sealed range coupling ≈0.8026 / 0.7842. Versus sealed wick coupling ≈0.0635 / −0.0896. Versus sealed #1209 ≈−0.0952 / −0.1424. Versus sealed #1208 ≈0.0404 / −0.0376. Versus sealed #1206 ≈−0.0767 / −0.1412. Versus sealed #1140 ≈0.0231 / −0.0486. Versus sealed #1137 ≈0.1851 / −0.1022. Versus sealed #1136 ≈0.2950 / 0.1860. Versus sealed change-size memory ≈0.3073 / 0.2624. Versus sealed #1204 std-ratio ≈0.3642 / 0.2360. Versus sealed #1194 max-ratio ≈0.3637 / 0.2552. The monotonic rescale hold did not fire. |Spearman| stayed below 0.995. Pair inversion stayed above 0.01 and below 0.99. Live maxdiff versus every sealed series stayed above 0.
- Size-form Spearman versus sealed crackle, snap, jerk, accel, max-share, median-gap, size dispersion, size skew, last-to-mean, the sealed half-window ratios, sealed level-coupling, and the sealed lag memories stayed below 0.995. Closest sealed size form was sealed size skew on EURUSD at ≈0.4949.

## Mechanism
- Live series：sign(window close displacement) × Pearson of look-window absolute tick-volume changes with the later-bar body length, mapped to `(corr+1)/2`.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Each finite pair is `|Δtv[j]|` with `|close[j] − open[j]|`. Drop non-finite pairs. Require at least 4 finite pairs. Skip if either side std ≤1e-12.
- Sealed #1211 is level-coupling. Sealed #1209 is lag-7. Sealed #1208 is lag-6. Sealed #1206 is lag-5. Sealed #1140 is lag-4. Sealed #1137 is lag-3. Sealed #1136 is lag-2. Sealed change-size memory is lag-1. Sealed range coupling, wick coupling, and close-step coupling already exist. The body-coupling series is not a rescale of those series on this line. Live body-coupling versus sealed #1211 maxdiff ≈0.4084 / 0.4551. Live body-coupling versus sealed close-step coupling maxdiff ≈0.1418 / 0.1275. Neither is a reprint.
- Level is the rolling mean of that coupling. Floor 0.64.
- `compute_tvacbc_z_level` pairs `|Δtv[j]|` with `|close[j] − open[j]|` and maps the correlation to (corr+1)/2, then signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD, at min_children=8 and at screen min_children=4. Geometry assert GEOM_OK. Modes TvacbcFail / TvacbcClear / TvacbcBoth.
- H1 look=24 is finite. H4 look=12 is also finite for this class. H4 look=12 is the tight case: look-1=11 changes, and this pairing forms 11 pairs, above the min 4 finite pairs. Recheck H4 finite EURUSD n=2137, XAUUSD n=2232.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud H1 probe min_children=8.
- EURUSD H1：n=8295, median ≈0.6430, std ≈0.1118, IQR ≈0.1612, near-median share ≈0.076. Not nearly constant. p10 ≈0.4991, p90 ≈0.7977.
- XAUUSD H1：n=8285, median ≈0.6572, std ≈0.1000, IQR ≈0.1453, near-median share ≈0.070. Not nearly constant. p10 ≈0.5303, p90 ≈0.7917.
- Probe versus generated maxdiff 0 on both books at min_children=8 and at screen min_children=4. Sealed #1211 level-coupling rebuild maxdiff 0. Sealed #1209 lag-7 rebuild maxdiff 0. Sealed #1208 lag-6 rebuild maxdiff 0. Sealed #1206 lag-5 rebuild maxdiff 0. Sealed #1140 lag-4 rebuild maxdiff 0. Live level differs from sealed level-coupling, range coupling, wick coupling, close-step coupling, lag-7, lag-6, lag-5, lag-4, lag-3, lag-2, change-size memory, sealed #1204 std-ratio, and sealed #1194 max-ratio. H4 look=12 is finite, EURUSD n=2137, XAUUSD n=2232.

## Neighbor gates
Cloud H1 Spearman, min_children=8. Hold if nearly constant, monotonic rescale Spearman ≥0.995 with pair inversion ≤0.01, |Spearman| ≥0.995, near-perfect inverse, near complement, live maxdiff versus a sealed series is 0, or pair inversion ≤0.01 or ≥0.99. The hold did not fire against sealed #1211 level-coupling, sealed range coupling, sealed wick coupling, sealed close-step coupling, sealed #1209 lag-7, sealed #1208 lag-6, sealed #1206 lag-5, sealed #1140 lag-4, sealed #1137 lag-3, sealed #1136 lag-2, sealed change-size memory, sealed #1204 std-ratio, sealed #1202 MAD-ratio, sealed #1200 IQR-ratio, sealed #1198 min-ratio, sealed #1196 median-ratio, sealed #1194 max-ratio, sealed #1192 size-ratio, sealed #1144 late-share, sealed #1175 time-centroid, sealed #1190 post-peak-share, sealed isolation, contrast, margin, switch, sign, separation, held #1178 order, or held pop.
- sealed #1211 level-coupling ≈0.5776 / 0.4838, inversion ≈0.2954 / 0.3329, maxdiff ≈0.4084 / 0.4551
- sealed volume-change-range-coupling ≈0.8026 / 0.7842, inversion ≈0.1942 / 0.2032, maxdiff ≈0.2918 / 0.3982
- sealed volume-change-wick-coupling ≈0.0635 / −0.0896, inversion ≈0.4796 / 0.5307, maxdiff ≈0.5679 / 0.4926
- sealed tick-volume-change-close-step-coupling ≈0.9887 / 0.9875, inversion ≈0.0290 / 0.0380, maxdiff ≈0.1418 / 0.1275
- sealed #1209 lag-7 ≈−0.0952 / −0.1424, inversion ≈0.5316 / 0.5464, maxdiff ≈0.5475 / 0.5362
- sealed #1208 lag-6 ≈0.0404 / −0.0376, inversion ≈0.4870 / 0.5133, maxdiff ≈0.5309 / 0.6261
- sealed #1206 lag-5 ≈−0.0767 / −0.1412, inversion ≈0.5257 / 0.5479
- sealed #1140 lag-4 ≈0.0231 / −0.0486, inversion ≈0.4920 / 0.5167
- sealed #1137 lag-3 ≈0.1851 / −0.1022, inversion ≈0.4386 / 0.5343
- sealed #1136 lag-2 ≈0.2950 / 0.1860, inversion ≈0.4004 / 0.4375
- sealed change-size memory ≈0.3073 / 0.2624, inversion ≈0.3964 / 0.4119, maxdiff ≈0.4140 / 0.4441
- sealed #1204 std-ratio ≈0.3642 / 0.2360, inversion ≈0.3760 / 0.4211
- sealed #1202 MAD-ratio ≈0.2424 / 0.1291, inversion ≈0.4183 / 0.4565
- sealed #1200 IQR-ratio ≈0.2845 / 0.1422, inversion ≈0.4038 / 0.4523
- sealed #1198 min-ratio ≈0.1133 / 0.0123, inversion ≈0.4626 / 0.4962
- sealed #1194 max-ratio ≈0.3637 / 0.2552, inversion ≈0.3763 / 0.4146
- sealed #1144 late-share ≈0.1160 / 0.1187, inversion ≈0.4609 / 0.4607
- sealed #1175 time-centroid ≈0.1134 / 0.1168, inversion ≈0.4616 / 0.4612
- held #1178 order ≈0.0698 / 0.0444, inversion ≈0.4768 / 0.4854
- held pop share ≈−0.0794 / −0.1124, inversion ≈0.5263 / 0.5380
- sealed max-share ≈0.4771 / 0.3359
- sealed accel size ≈0.0764 / −0.0263

SHARE_HOLD false. NAMED_HOLD false. SEALED_SIZE_HOLD false. IDENTITY_HOLD false. BODY_COUPLING_HOLD false. BODY_COUPLING_REPRINT_HOLD false. BODY_COUPLING_GEOMETRY_HOLD false. SURVIVOR. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series. The closest named neighbor by absolute Spearman is sealed close-step coupling on EURUSD at ≈0.9887. XAUUSD closest is sealed close-step coupling at ≈0.9875, then sealed range coupling at ≈0.7842. That stays below the 0.995 hold gate, and the pair inversion stays above 0.01 and below 0.99.

Screen resample min_children=4 reprint, not the identity gate: versus sealed close-step coupling ≈0.9900 / 0.9883. Versus sealed #1211 ≈0.5777 / 0.4841. Versus range coupling ≈0.8028 / 0.7840. Versus sealed #1209 ≈−0.0960 / −0.1361. Versus sealed #1208 ≈0.0409 / −0.0346. Versus sealed #1206 ≈−0.0762 / −0.1475. Versus sealed #1140 ≈0.0230 / −0.0470. Versus change-size memory ≈0.3071 / 0.2623. Versus sealed #1204 ≈0.3634 / 0.2343. Versus sealed #1194 ≈0.3628 / 0.2552. Holds still did not fire. EURUSD screen median ≈0.6430. XAUUSD screen median ≈0.6569.

## Cloud screen
Cloud screen is not the seal. Source `local_npz_cache_force_fetch_false`.
Cloud prescreen hits 1/6. EURUSD H1 Fail n_is=109 e_is=−0.0168；Clear n_is=34 e_is=−0.5029；Both n_is=118 e_is=0.0713. XAUUSD H1 Fail n_is=112 e_is=−0.1969；Clear n_is=28 e_is=−0.2001；Both n_is=120 e_is=−0.1642. One cell has n_is≥50 and e_is>0, so the full 24 opened. EURUSD Both is not IS-stable: e_oos negative and oos_keep negative.
`THICK_EDGE_TVACBCHTF_ZERO_FAMILY_EXHAUSTED`. Pass 0/24.
Best scanned nonpass proxy ≈0.0899%/day on `GBPUSD-TVACBCHTF-H1-TvacbcFail-L24-M2-R48-TS48`, n_is=90, e_is negative, not admitted, below 0.611%/day.
Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.
Cloud log `research/evidence/_tvacbc_screen_run.log` left uncommitted. Probe `lib/a6research/scripts/_probe_tvacbc.py` left uncommitted. Recheck `lib/a6research/scripts/_tmp_recheck_tvacbc.py` left uncommitted. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_body_coupling_htf_2026_12_12/`.
Cloud screen SHA `2a2cbf096e0e6704e4f63c445d1f791c83191b8a`. The cloud screen is not the seal. The local desk seal is the seal.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD bars sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD bars sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD bars sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD bars sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Public bars were not downloaded.

Runner next family, not opened：`none-body-coupling-opened-this-tip`. Lag-8 stays held. Lag-9 and later lags stay closed. Floor-isolation, order, half-window ratios, #1128, and pop stay held.
Cloud screen is not the seal. Do not treat the cloud ZERO_FAMILY_EXHAUSTED 0/24 as the seal.

## Local screen
Local desk seal on DESKTOP-PKSLKH3. Cloud screen is not the seal.
Identity, geometry, and neighbor recheck cleared before the screen. Geometry assert GEOM_OK. Live rolling body-coupling matches the frozen rebuild, maxdiff 0 at min_children=8 and at screen min_children=4. The rebuild pairs `|Δtv[j]|` with later-bar body length `|close[j] − open[j]|`, maps Pearson to `(corr+1)/2`, and takes the rolling mean. Live level differs from sealed #1211 level-coupling, sealed close-step coupling, sealed range coupling, sealed wick coupling, sealed #1209 lag-7, sealed #1208 lag-6, sealed #1206 lag-5, sealed #1140 lag-4, sealed #1137 lag-3, sealed #1136 lag-2, sealed change-size memory, sealed #1204 std-ratio, sealed #1202 MAD-ratio, sealed #1200 IQR-ratio, sealed #1198 min-ratio, sealed #1196 median-ratio, sealed #1194 max-ratio, sealed #1192 size-ratio, late-share, time-centroid, post-peak-share, isolation, contrast, margin, switch, sign, separation, accel, max-share, held #1178 order, and held pop. Strategy calls `compute_tvacbc_z_level(bars, look)`. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782. Floor 0.64. LOOK_H1=24. LOOK_H4=12.

Local screen H1 resample min_children=4. Seed 1213. EURUSD H1 bars 8344. EURUSD n=8297, median ≈0.642983, std ≈0.111796, IQR ≈0.161264, near-median ≈0.076052. XAUUSD H1 bars 8341. XAUUSD n=8294, median ≈0.656900, std ≈0.100016, IQR ≈0.145127, near-median ≈0.070051. Nearly constant did not fire. H4 finite n: EURUSD 2137, XAUUSD 2232. Locked H4 look=12 formed 11 pairs on every measured window. Finite pairs stayed 11, above the 4-pair floor. Windows below 4 pairs: 0. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160. Cloud identity figures used min_children=8 and are not the desk seal. Local min_children=8 reprint matched the cloud identity figures within rounding: EURUSD n=8295 median ≈0.642983, XAUUSD n=8285 median ≈0.657165, versus sealed close-step coupling Spearman ≈0.988664 / 0.987474, inversion ≈0.027500 / 0.039100, maxdiff ≈0.141774 / 0.127463. Versus sealed #1211 ≈0.577567 / 0.483774. Versus sealed range coupling ≈0.802633 / 0.784189. Versus sealed wick coupling ≈0.063483 / −0.089567. Versus sealed #1209 ≈−0.095202 / −0.142371. Local seed 1213 inversion versus sealed close-step coupling is the desk inversion. The cloud inversion figures are not the desk seal.

Hold if live maxdiff is 0 versus a sealed series, or if |Spearman| ≥0.995, or if pair inversion ≤0.01 or ≥0.99, or a near-perfect inverse, complement, or nearly constant level. NAMED_HOLDS []. NEIGHBOR_HOLDS []. SEALED_SIZE_HOLDS []. REPRINT_HOLDS []. PAIR_HOLDS []. SCREEN_OK True.
- Local H1 versus sealed close-step coupling Spearman ≈0.989988 / 0.988256, inversion ≈0.025800 / 0.036500, maxdiff ≈0.141774 / 0.127463. That stayed below the 0.995 hold gate, pair inversion stayed above 0.01 and below 0.99, and live maxdiff was not 0.
- Versus sealed #1211 level-coupling ≈0.577749 / 0.484112, maxdiff ≈0.408449 / 0.455140.
- Versus sealed range coupling ≈0.802775 / 0.783976, maxdiff ≈0.291826 / 0.398175.
- Versus sealed wick coupling ≈0.063472 / −0.085932, maxdiff ≈0.567922 / 0.492605.
- Versus sealed #1209 lag-7 ≈−0.096024 / −0.136067, inversion ≈0.531700 / 0.539500, maxdiff ≈0.547512 / 0.536159.
- Versus sealed change-size memory ≈0.307140 / 0.262281, inversion ≈0.393150 / 0.419850, maxdiff ≈0.414044 / 0.444140.
- Versus sealed #1204 std-ratio ≈0.363394 / 0.234306. Versus sealed #1194 max-ratio ≈0.362848 / 0.253622.
- Versus sealed contrast ≈0.482139 / 0.345231. Versus sealed max-share ≈0.476794 / 0.335395.
- Complements stayed inside the gates. Lag-8 stays held. Range-ratio, #1178 order, pop, #1128, and floor-isolation stay held.

The monotonic rescale hold did not fire. The closest named neighbor by absolute Spearman on the screen resample is sealed close-step coupling on EURUSD at ≈0.989988. XAUUSD closest is sealed close-step coupling at ≈0.988256, then sealed range coupling at ≈0.783976. Spearman stayed below 0.995.

Local prescreen hits **1／6**. EURUSD H1 Fail n_is=109 e_is=−0.0168；Clear n_is=34 e_is=−0.5029；Both n_is=118 e_is=0.0713. XAUUSD H1 Fail n_is=112 e_is=−0.1969；Clear n_is=28 e_is=−0.2001；Both n_is=120 e_is=−0.1642. One cell has n_is≥50 and e_is>0, so the full 24 opened. EURUSD Both is not IS-stable: e_oos negative and oos_keep negative. The local cell counts matched the cloud prescreen figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status：`THICK_EDGE_TVACBCHTF_ZERO_FAMILY_EXHAUSTED` **0／24**. Declared 24. Best scanned nonpass proxy ≈0.0899%/day on `GBPUSD-TVACBCHTF-H1-TvacbcFail-L24-M2-R48-TS48`, n_is=90, e_is=−0.2963, e_oos=0.3414, proxy 0.0008985955940714908, not admitted, below 0.611%/day. No passer cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_tvacbc_seal_run.log`. Local recheck log `research/evidence/_tvacbc_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_body_coupling_htf_2026_12_12/`. Local screen finished 2026-12-12 22:46 HKT.

Runner next family, not opened：`none-body-coupling-opened-this-tip`. Lag-8 stays held. Lag-9 and later lags stay closed. Floor-isolation, order, half-window ratios, range-ratio, #1128, and pop stay held.
Local seal commit 6e7710125c2e840a95295cffc798888ba22aa534. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal.
Do not merge #1212, #1211, #1210, or any earlier PR.
Do not reseal #1212, #1211, or #1210.
