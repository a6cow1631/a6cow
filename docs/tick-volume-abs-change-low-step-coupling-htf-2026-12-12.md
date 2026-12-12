# tick-volume-abs-change-low-step-coupling-htf — Track 1 TVACLSC

整理時間：2026-12-12 23:42（香港時間 UTC+8）  
Worker：local cache · Exness M5  
Branch：`cursor/tick-volume-abs-change-low-step-coupling-htf-3a4a`  
Cloud screen：`THICK_EDGE_TVACLSCHTF_PRESCREEN_FAIL` 0／6. Full 24 not opened.  
Local desk seal：`THICK_EDGE_TVACLSCHTF_PRESCREEN_FAIL` 0／6. Full 24 stayed closed.  
Cloud screen SHA `d18d6167370453c8d8c9090e8c3c2f157488d8bd`. Cloud screen is not the seal. The local desk seal is the seal.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Geometry is not a daily rate.

## Upstream
- #1217 TVACHSC：local seal PRESCREEN_FAIL 0／6. Accepted head `17b49db29cad320d7b6cf2aea2a1f4e3ed9a1d28`
- Seal SHA `f7f6da636430d7c92c818c44810e39df67a53080`
- This tip is built from the #1217 accepted head. Merge-base versus that head is `17b49db29cad320d7b6cf2aea2a1f4e3ed9a1d28`.
- #1217 stays unmerged. #1217 was not resealed. High-step coupling stays closed. Open-step coupling stays closed.
- Lag-8 stays held. Lag-9 and later lags stay closed. LOOK_H4 stayed 12. The 4-pair floor stayed. Locked H4 look=12 yields 11 absolute changes, so every lag from 8 upward forms fewer than 4 finite pairs. The lag-memory chain is closed at sealed lag-7.
- Held #1178 is not a base. Floor-isolation and order stay held. Half-window std ratio, MAD ratio, IQR ratio, min ratio, median ratio, max ratio, and size ratio were not reopened. Half-window range ratio stays held.
- The half-window ratio layer is closed. The peak-trough family stays closed. Twenty-first-diff and later differences stay closed.
- Pop stays held. #1128 stays held.
- Size-skew, kurtosis, and other higher moments stay closed.
- Run and sign-run features stay closed.
- High-step coupling stays closed after #1217. Open-step coupling stays closed after #1215. Body-coupling stays closed after #1213. Level-coupling stays closed after #1211.
- The accepted #1217 runner names no next class: `none-high-step-coupling-opened-this-tip`. This class is `tick-volume-abs-change-low-step-coupling-htf`. Identity, geometry, and neighbor gates cleared, including live maxdiff versus sealed #1217 high-step, sealed #1215 open-step, sealed #1213 body-coupling, sealed #1211 level-coupling, sealed range coupling, sealed wick coupling, sealed close-step coupling, sealed lag-7, and the earlier lag memories. This class opened.
- Low-step coupling is the Pearson of look-window `|Δtv[j]|` with the later-bar low step `|low[j] − low[j−1]|`, mapped to `(corr+1)/2`. Level is the rolling mean. Floor 0.61, near the EURUSD median ≈0.6155. It is not a lag memory, not sealed #1217 high-step coupling, not sealed #1215 open-step coupling, not sealed #1213 body-coupling, not sealed #1211 level-coupling, not sealed range coupling, not sealed wick coupling, not sealed close-step coupling, not sealed #1209 lag-7, not sealed #1208 lag-6, not sealed #1206 lag-5, not sealed #1140 lag-4, not sealed #1137 lag-3, not sealed #1136 lag-2, and not sealed change-size lag-1 memory. Cloud H1 Spearman versus sealed #1217 ≈0.1151 / 0.1069. Inversion ≈0.4624 / 0.4646. Versus sealed #1215 ≈0.3966 / 0.3292. Inversion ≈0.3622 / 0.3876. Versus sealed close-step coupling ≈0.4385 / 0.4180. Inversion ≈0.3475 / 0.3540. Versus sealed range coupling ≈0.4406 / 0.4564. Versus sealed #1213 ≈0.4158 / 0.4043. Versus sealed #1211 ≈0.4331 / 0.4031. Versus sealed wick coupling ≈0.1826 / 0.1566. Versus sealed #1209 ≈−0.0044 / −0.0665. Versus sealed #1208 ≈−0.0906 / 0.0520. Versus sealed #1206 ≈−0.0226 / −0.0896. Versus sealed #1140 ≈−0.0547 / −0.0618. Versus sealed #1137 ≈0.0723 / −0.1666. Versus sealed #1136 ≈0.1895 / 0.1146. Versus sealed change-size memory ≈0.3388 / 0.3354. Versus sealed #1204 std-ratio ≈0.2515 / 0.2504. Versus sealed #1194 max-ratio ≈0.2451 / 0.2353. The monotonic rescale hold did not fire. |Spearman| stayed below 0.995. Pair inversion stayed above 0.01 and below 0.99. Live maxdiff versus every sealed series stayed above 0.
- Size-form Spearman versus sealed crackle, snap, jerk, accel, max-share, median-gap, size dispersion, size skew, last-to-mean, the sealed half-window ratios, sealed level-coupling, sealed body-coupling, sealed open-step coupling, sealed high-step coupling, and the sealed lag memories stayed below 0.995. Closest named neighbor is sealed range coupling on XAUUSD at ≈0.4564, then EURUSD close-step coupling at ≈0.4385 and EURUSD range coupling at ≈0.4406.
- Unused pairings prechecked and not opened: mid-step, close-location, body-share, signed close-step, upper-wick, lower-wick. Mid-step sat closer to sealed high-step. Body-share sat closer to sealed body and close-step. Lower wick and upper wick sat closer to sealed wick coupling.

## Mechanism
- Live series：sign(window close displacement) × Pearson of look-window absolute tick-volume changes with the later-bar low step, mapped to `(corr+1)/2`.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Each finite pair is `|Δtv[j]|` with `|low[j] − low[j−1]|`. Drop non-finite pairs. Require at least 4 finite pairs. Skip if either side std ≤1e-12.
- Sealed #1217 is high-step coupling. Sealed #1215 is open-step coupling. Sealed #1213 is body-coupling. Sealed #1211 is level-coupling. Sealed #1209 is lag-7. Sealed #1208 is lag-6. Sealed #1206 is lag-5. Sealed #1140 is lag-4. Sealed #1137 is lag-3. Sealed #1136 is lag-2. Sealed change-size memory is lag-1. Sealed range coupling, wick coupling, and close-step coupling already exist. The low-step series is not a rescale of those series on this line. Live low-step versus sealed #1217 high-step maxdiff ≈0.4652 / 0.5084. Live low-step versus sealed #1215 open-step maxdiff ≈0.4170 / 0.4836. Live low-step versus sealed close-step coupling maxdiff ≈0.3875 / 0.4184. Live low-step versus sealed range coupling maxdiff ≈0.4557 / 0.4471. None is a reprint.
- Level is the rolling mean of that coupling. Floor 0.61.
- `compute_tvaclsc_z_level` pairs `|Δtv[j]|` with `|low[j] − low[j−1]|` and maps the correlation to (corr+1)/2, then signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD, at min_children=8 and at screen min_children=4. Geometry assert GEOM_OK. Modes TvaclscFail / TvaclscClear / TvaclscBoth.
- H1 look=24 is finite. H4 look=12 is also finite for this class. H4 look=12 is the tight case: look-1=11 changes, and this pairing forms 11 pairs, above the min 4 finite pairs. Recheck H4 finite EURUSD n=2137, XAUUSD n=2232.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud H1 probe min_children=8. Source `local_npz_cache_force_fetch_false`.
- EURUSD H1：n=8295, median ≈0.6155, std ≈0.1050, IQR ≈0.1472, near-median share ≈0.077. Not nearly constant. p10 ≈0.4838, p90 ≈0.7627.
- XAUUSD H1：n=8285, median ≈0.6693, std ≈0.1025, IQR ≈0.1419, near-median share ≈0.077. Not nearly constant. p10 ≈0.5446, p90 ≈0.8141.
- Probe versus generated maxdiff 0 on both books at min_children=8 and at screen min_children=4. Sealed #1217 high-step rebuild maxdiff 0. Sealed #1215 open-step rebuild maxdiff 0. Sealed #1213 body-coupling rebuild maxdiff 0. Sealed #1211 level-coupling rebuild maxdiff 0. Sealed #1209 lag-7 rebuild maxdiff 0. Sealed #1208 lag-6 rebuild maxdiff 0. Sealed #1206 lag-5 rebuild maxdiff 0. Sealed #1140 lag-4 rebuild maxdiff 0. Live level differs from sealed high-step, open-step, body-coupling, level-coupling, range coupling, wick coupling, close-step coupling, lag-7, lag-6, lag-5, lag-4, lag-3, lag-2, change-size memory, sealed #1204 std-ratio, and sealed #1194 max-ratio. H4 look=12 is finite, EURUSD n=2137, XAUUSD n=2232.

## Neighbor gates
Cloud H1 Spearman, min_children=8. Hold if nearly constant, monotonic rescale Spearman ≥0.995 with pair inversion ≤0.01, |Spearman| ≥0.995, near-perfect inverse, near complement, live maxdiff versus a sealed series is 0, or pair inversion ≤0.01 or ≥0.99. The hold did not fire against sealed #1217 high-step, sealed #1215 open-step, sealed #1213 body-coupling, sealed #1211 level-coupling, sealed range coupling, sealed wick coupling, sealed close-step coupling, sealed #1209 lag-7, sealed #1208 lag-6, sealed #1206 lag-5, sealed #1140 lag-4, sealed #1137 lag-3, sealed #1136 lag-2, sealed change-size memory, sealed #1204 std-ratio, sealed #1202 MAD-ratio, sealed #1200 IQR-ratio, sealed #1198 min-ratio, sealed #1196 median-ratio, sealed #1194 max-ratio, sealed #1192 size-ratio, sealed #1144 late-share, sealed #1175 time-centroid, sealed #1190 post-peak-share, sealed isolation, contrast, margin, switch, sign, separation, held #1178 order, or held pop.
- sealed #1217 high-step coupling ≈0.1151 / 0.1069, inversion ≈0.4624 / 0.4646, maxdiff ≈0.4652 / 0.5084
- sealed #1215 open-step coupling ≈0.3966 / 0.3292, inversion ≈0.3622 / 0.3876, maxdiff ≈0.4170 / 0.4836
- sealed #1213 body-coupling ≈0.4158 / 0.4043, inversion ≈0.3562 / 0.3592, maxdiff ≈0.3828 / 0.4217
- sealed #1211 level-coupling ≈0.4331 / 0.4031, inversion ≈0.3501 / 0.3620, maxdiff ≈0.4320 / 0.4705
- sealed volume-change-range-coupling ≈0.4406 / 0.4564, inversion ≈0.3470 / 0.3395, maxdiff ≈0.4557 / 0.4471
- sealed volume-change-wick-coupling ≈0.1826 / 0.1566, inversion ≈0.4386 / 0.4472, maxdiff ≈0.5201 / 0.4924
- sealed tick-volume-change-close-step-coupling ≈0.4385 / 0.4180, inversion ≈0.3475 / 0.3540, maxdiff ≈0.3875 / 0.4184
- sealed #1209 lag-7 ≈−0.0044 / −0.0665, inversion ≈0.5017 / 0.5221, maxdiff ≈0.5204 / 0.5684
- sealed #1208 lag-6 ≈−0.0906 / 0.0520, inversion ≈0.5305 / 0.4832, maxdiff ≈0.5279 / 0.6047
- sealed #1206 lag-5 ≈−0.0226 / −0.0896, inversion ≈0.5073 / 0.5305
- sealed #1140 lag-4 ≈−0.0547 / −0.0618, inversion ≈0.5184 / 0.5196
- sealed #1137 lag-3 ≈0.0723 / −0.1666, inversion ≈0.4758 / 0.5559
- sealed #1136 lag-2 ≈0.1895 / 0.1146, inversion ≈0.4367 / 0.4616
- sealed change-size memory ≈0.3388 / 0.3354, inversion ≈0.3851 / 0.3872, maxdiff ≈0.4129 / 0.4397
- sealed #1204 std-ratio ≈0.2515 / 0.2504, inversion ≈0.4148 / 0.4165
- sealed #1202 MAD-ratio ≈0.2036 / 0.2046, inversion ≈0.4319 / 0.4324
- sealed #1200 IQR-ratio ≈0.2172 / 0.2034, inversion ≈0.4271 / 0.4329
- sealed #1198 min-ratio ≈0.0681 / 0.0543, inversion ≈0.4773 / 0.4820
- sealed #1194 max-ratio ≈0.2451 / 0.2353, inversion ≈0.4173 / 0.4215
- sealed #1144 late-share ≈0.0606 / 0.1529, inversion ≈0.4793 / 0.4494
- sealed #1175 time-centroid ≈0.0531 / 0.1545, inversion ≈0.4819 / 0.4487
- held #1178 order ≈0.0563 / 0.0679, inversion ≈0.4810 / 0.4775
- held pop share ≈−0.0728 / −0.0511, inversion ≈0.5246 / 0.5173
- sealed max-share EURUSD ≈0.3549, XAUUSD ≈0.2122
- sealed size skew on EURUSD ≈0.3311

SHARE_HOLD false. NAMED_HOLD false. SEALED_SIZE_HOLD false. IDENTITY_HOLD false. LOW_STEP_COUPLING_HOLD false. LOW_STEP_COUPLING_REPRINT_HOLD false. LOW_STEP_COUPLING_GEOMETRY_HOLD false. SURVIVOR. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series. The closest named neighbor by absolute Spearman is sealed range coupling on XAUUSD at ≈0.4564. EURUSD closest is sealed range coupling at ≈0.4406, then sealed close-step coupling at ≈0.4385. That stays below the 0.995 hold gate, and the pair inversion stays above 0.01 and below 0.99.

Screen resample min_children=4 reprint, not the identity gate: versus sealed range coupling ≈0.4388 / 0.4594. Versus sealed #1217 high-step ≈0.1129 / 0.1079. Versus sealed #1215 open-step ≈0.3981 / 0.3349. Versus sealed #1213 ≈0.4172 / 0.4066. Versus sealed #1211 ≈0.4340 / 0.4047. Versus close-step coupling ≈0.4391 / 0.4213. Versus wick coupling ≈0.1814 / 0.1606. Versus sealed #1209 ≈−0.0068 / −0.0617. Versus sealed change-size memory ≈0.3395 / 0.3353. Versus sealed #1204 ≈0.2475 / 0.2468. Versus sealed #1194 ≈0.2417 / 0.2321. Holds still did not fire. EURUSD screen median ≈0.6149. XAUUSD screen median ≈0.6690.

## Cloud screen
Cloud screen is not the seal. Source `local_npz_cache_force_fetch_false`.
Cloud prescreen hits 0/6. EURUSD H1 Fail n_is=114 e_is=−0.0740；Clear n_is=35 e_is=−0.3272；Both n_is=128 e_is=−0.0631. XAUUSD H1 Fail n_is=156 e_is=−0.2014；Clear n_is=30 e_is=−0.4639；Both n_is=164 e_is=−0.2386. No cell has n_is≥50 and e_is>0, so the full 24 stayed closed. All six e_is are negative.
`THICK_EDGE_TVACLSCHTF_PRESCREEN_FAIL`. Pass 0/6. Declared 24.
Best scanned nonpass proxy is about 0.0259%/day on `XAUUSD-TVACLSCHTF-H1-TvaclscBoth-L24-M2-R48-TS48`, n_is=164, e_is=−0.2386, e_oos=+0.0576, not admitted, below 0.611%/day.
Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.
Cloud log `research/evidence/_tvaclsc_screen_run.log` left uncommitted. Probe `lib/a6research/scripts/_probe_tvaclsc.py` left uncommitted. Recheck `lib/a6research/scripts/_tmp_recheck_tvaclsc.py` left uncommitted. Precheck `lib/a6research/scripts/_tmp_precheck_after_high_step.py` left uncommitted. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_low_step_coupling_htf_2026_12_12/`.
Cloud screen SHA `d18d6167370453c8d8c9090e8c3c2f157488d8bd`. The following commit records this SHA. The cloud screen is not the seal. The local desk seal is the seal.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD bars sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD bars sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. Public bars were not downloaded. GBPUSD and XAGUSD were not scanned because the prescreen stayed closed.

Runner next family, not opened：`none-low-step-coupling-opened-this-tip`. Lag-8 stays held. Lag-9 and later lags stay closed. Floor-isolation, order, half-window ratios, #1128, and pop stay held. High-step coupling stays closed. Open-step coupling stays closed.
Cloud screen is not the seal. Do not treat the cloud PRESCREEN_FAIL 0/6 as the seal.
Do not merge. Do not reseal #1217 or #1215.

## Local screen
Local desk seal on DESKTOP-PKSLKH3. Cloud screen is not the seal.
Identity, geometry, neighbor, and locked H4 look=12 pair-floor recheck cleared before the screen. Geometry assert GEOM_OK. Live rolling low-step coupling matches the frozen rebuild, maxdiff 0 at min_children=8 and at screen min_children=4. The rebuild pairs `|Δtv[j]|` with the later-bar low step `|low[j] − low[j−1]|`, maps Pearson to `(corr+1)/2`, and takes the rolling mean. Kept #1217 high-step coupling matches the sealed #1217 module, maxdiff 0. Kept #1215 open-step coupling matches the sealed #1215 module, maxdiff 0. Kept #1213 body-coupling matches the sealed #1213 module, maxdiff 0. Live level differs from sealed #1217 high-step, sealed #1215 open-step, sealed #1213 body-coupling, sealed #1211 level-coupling, sealed close-step coupling, sealed range coupling, sealed wick coupling, sealed #1209 lag-7, sealed #1208 lag-6, sealed #1206 lag-5, sealed #1140 lag-4, sealed #1137 lag-3, sealed #1136 lag-2, sealed change-size memory, sealed #1204 std-ratio, sealed #1202 MAD-ratio, sealed #1200 IQR-ratio, sealed #1198 min-ratio, sealed #1196 median-ratio, sealed #1194 max-ratio, sealed #1192 size-ratio, late-share, time-centroid, post-peak-share, isolation, contrast, margin, switch, sign, separation, accel, max-share, held #1178 order, and held pop. Strategy calls `compute_tvaclsc_z_level(bars, look)`. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782. Floor 0.61. LOOK_H1=24. LOOK_H4=12.

Local min_children=8 reprint matched the handoff identity figures. EURUSD H1 bars 8342. EURUSD n=8295, median ≈0.615493, std ≈0.104952, IQR ≈0.147196, near-median ≈0.077275. XAUUSD H1 bars 8332. XAUUSD n=8285, median ≈0.669286, std ≈0.102532, IQR ≈0.141871, near-median ≈0.077007. Nearly constant did not fire. Versus sealed #1217 high-step Spearman ≈0.115120 / 0.106876, inversion ≈0.463000 / 0.463350, maxdiff ≈0.465151 / 0.508388. Versus sealed #1215 open-step ≈0.396627 / 0.329219, inversion ≈0.357700 / 0.387400, maxdiff ≈0.417008 / 0.483558. Versus sealed range coupling ≈0.440592 / 0.456426, inversion ≈0.347650 / 0.338700, maxdiff ≈0.455680 / 0.447109. Versus sealed #1213 body-coupling ≈0.415765 / 0.404298, inversion ≈0.354050 / 0.355200, maxdiff ≈0.382757 / 0.421678. Versus sealed #1211 ≈0.433127 / 0.403114. Local seed 1220 inversion is the desk inversion. The cloud inversion figures are not the desk seal. Spearman matched the handoff within rounding. Seed-1220 inversion is the desk figure where it differs from the handoff approximation.

Local screen H1 resample min_children=4. Seed 1220. EURUSD H1 bars 8344. EURUSD n=8297, median ≈0.614907, std ≈0.105005, IQR ≈0.147524, near-median ≈0.075690. XAUUSD H1 bars 8341. XAUUSD n=8294, median ≈0.668997, std ≈0.102797, IQR ≈0.142340, near-median ≈0.075959. Nearly constant did not fire. H4 finite n: EURUSD 2137, XAUUSD 2232. Locked H4 look=12 formed 11 pairs on every measured window. Finite pairs stayed 11, above the 4-pair floor. Windows below 4 pairs: 0. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160.

Hold if live maxdiff is 0 versus a sealed series, or if |Spearman| ≥0.995, or if pair inversion ≤0.01 or ≥0.99, or a near-perfect inverse, complement, or nearly constant level. NAMED_HOLDS []. NEIGHBOR_HOLDS []. SEALED_SIZE_HOLDS []. REPRINT_HOLDS []. PAIR_HOLDS []. SCREEN_OK True. SCREEN_OK_ALL True.
- Local H1 versus sealed #1217 high-step Spearman ≈0.112925 / 0.107889, inversion ≈0.463150 / 0.464150, maxdiff ≈0.465151 / 0.508388.
- Versus sealed #1215 open-step ≈0.398110 / 0.334909, inversion ≈0.357700 / 0.381250, maxdiff ≈0.417008 / 0.483558.
- Versus sealed range coupling ≈0.438821 / 0.459415, inversion ≈0.349200 / 0.335400, maxdiff ≈0.455680 / 0.447109.
- Versus sealed #1213 body-coupling ≈0.417170 / 0.406586, inversion ≈0.352350 / 0.355400, maxdiff ≈0.382757 / 0.421678.
- Versus sealed #1211 level-coupling ≈0.433965 / 0.404680, maxdiff ≈0.431994 / 0.470466.
- Versus sealed close-step coupling ≈0.439092 / 0.421275, inversion ≈0.346050 / 0.350550, maxdiff ≈0.387544 / 0.418395.
- Versus sealed wick coupling ≈0.181426 / 0.160608, maxdiff ≈0.520111 / 0.492366.
- Versus sealed #1209 lag-7 ≈−0.006818 / −0.061664, inversion ≈0.510300 / 0.520450, maxdiff ≈0.520414 / 0.568424.
- Versus sealed change-size memory ≈0.339537 / 0.335340. Versus sealed #1204 std-ratio ≈0.247548 / 0.246773. Versus sealed #1194 max-ratio ≈0.241749 / 0.232081.
- Complements stayed inside the gates. Lag-8 stays held. Range-ratio, #1178 order, pop, #1128, and floor-isolation stay held.

The monotonic rescale hold did not fire. The closest named neighbor by absolute Spearman on the screen resample is sealed range coupling on XAUUSD at ≈0.459415. EURUSD closest is sealed close-step coupling at ≈0.439092, then sealed range coupling at ≈0.438821. Spearman stayed below 0.995. Pair inversion stayed above 0.01 and below 0.99. Live maxdiff stayed above 0.

Local prescreen hits **0／6**. EURUSD H1 Fail n_is=114 e_is=−0.0740；Clear n_is=35 e_is=−0.3272；Both n_is=128 e_is=−0.0631. XAUUSD H1 Fail n_is=156 e_is=−0.2014；Clear n_is=30 e_is=−0.4639；Both n_is=164 e_is=−0.2386. No cell has n_is≥50 and e_is>0, so the full 24 stayed closed. All six e_is are negative. The local cell counts matched the cloud prescreen figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status：`THICK_EDGE_TVACLSCHTF_PRESCREEN_FAIL` **0／6**. Declared 24. Best scanned nonpass proxy is about 0.0259%/day on `XAUUSD-TVACLSCHTF-H1-TvaclscBoth-L24-M2-R48-TS48`, n_is=164, e_is=−0.2386, e_oos=+0.0576, proxy 0.0002591859667555461, not admitted, below 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. GBPUSD and XAGUSD were not scanned because the prescreen stayed closed. Local log `research/evidence/_tvaclsc_seal_run.log`. Local recheck log `research/evidence/_tvaclsc_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_low_step_coupling_htf_2026_12_12/`. Local screen finished 2026-12-12 23:41 HKT.

Runner next family, not opened：`none-low-step-coupling-opened-this-tip`. Lag-8 stays held. Lag-9 and later lags stay closed. Floor-isolation, order, half-window ratios, range-ratio, #1128, and pop stay held. High-step coupling stays closed. Open-step coupling stays closed.
Local seal commit bb586e49350d7b545e10e812e6c088f57201ed9d. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal.
Do not merge #1219, #1218, #1217, #1216, or any earlier PR.
Do not reseal #1219, #1218, #1217, or #1216.
#1219 stays held and was not sealed.
