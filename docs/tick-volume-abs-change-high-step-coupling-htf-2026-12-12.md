# tick-volume-abs-change-high-step-coupling-htf — Track 1 TVACHSC

整理時間：2026-12-12 23:06（香港時間 UTC+8）  
Worker：local cache · Exness M5  
Branch：`cursor/tick-volume-abs-change-high-step-coupling-htf-3a4a`  
Cloud screen：`THICK_EDGE_TVACHSCHTF_PRESCREEN_FAIL` 0／6. Full 24 not opened.  
Cloud screen is not the seal. The local desk seal is the seal.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Geometry is not a daily rate.

## Upstream
- #1215 TVACOSC：local seal PRESCREEN_FAIL 0／6. Accepted head `24225a288122674460b53b453256618fa1bcf546`
- Seal SHA `5a3a21306d089c35064c6f2d34ccee43b95539d8`
- This tip is built from the #1215 head. Merge-base versus that head is `24225a288122674460b53b453256618fa1bcf546`. Merge-base versus accepted #1213 head stayed `1e451d347cba337de8b7e22c237bf87c1a45d37e`.
- Lag-8 stays held. Lag-9 and later lags stay closed. LOOK_H4 stayed 12. The 4-pair floor stayed. Locked H4 look=12 yields 11 absolute changes, so every lag from 8 upward forms fewer than 4 finite pairs. The lag-memory chain is closed at sealed lag-7.
- Held #1178 is not a base. Floor-isolation and order stay held. Half-window std ratio, MAD ratio, IQR ratio, min ratio, median ratio, max ratio, and size ratio were not reopened. Half-window range ratio stays held.
- The half-window ratio layer is closed. The peak-trough family stays closed. Twenty-first-diff and later differences stay closed.
- Pop stays held. #1128 stays held.
- Size-skew, kurtosis, and other higher moments stay closed.
- Run and sign-run features stay closed.
- Open-step coupling stays closed after #1215. Body-coupling stays closed after #1213. Level-coupling stays closed after #1211.
- The accepted #1215 runner names no next class. This class is `tick-volume-abs-change-high-step-coupling-htf`. Identity, geometry, and neighbor gates cleared, including live maxdiff versus sealed #1215 open-step, sealed #1213 body-coupling, sealed #1211 level-coupling, sealed range coupling, sealed wick coupling, sealed close-step coupling, sealed lag-7, and the earlier lag memories. This class opened.
- High-step coupling is the Pearson of look-window `|Δtv[j]|` with the later-bar high step `|high[j] − high[j−1]|`, mapped to `(corr+1)/2`. Level is the rolling mean. Floor 0.63, near the EURUSD median ≈0.6338. It is not a lag memory, not sealed #1215 open-step coupling, not sealed #1213 body-coupling, not sealed #1211 level-coupling, not sealed range coupling, not sealed wick coupling, not sealed close-step coupling, not sealed #1209 lag-7, not sealed #1208 lag-6, not sealed #1206 lag-5, not sealed #1140 lag-4, not sealed #1137 lag-3, not sealed #1136 lag-2, and not sealed change-size lag-1 memory. Cloud H1 Spearman versus sealed #1215 ≈0.3815 / 0.3261. Inversion ≈0.3717 / 0.3885. Versus sealed close-step coupling ≈0.4516 / 0.3351. Inversion ≈0.3407 / 0.3853. Versus sealed range coupling ≈0.4930 / 0.4016. Versus sealed #1213 ≈0.4370 / 0.3184. Versus sealed #1211 ≈0.4446 / 0.3901. Versus sealed wick coupling ≈0.2691 / 0.2331. Versus sealed #1209 ≈−0.1036 / −0.0990. Versus sealed #1208 ≈−0.0388 / 0.0235. Versus sealed #1206 ≈−0.1047 / −0.1151. Versus sealed #1140 ≈−0.0459 / −0.0639. Versus sealed #1137 ≈0.1709 / −0.1127. Versus sealed #1136 ≈0.1872 / 0.1247. Versus sealed change-size memory ≈0.4031 / 0.3109. Versus sealed #1204 std-ratio ≈0.2892 / 0.1097. Versus sealed #1194 max-ratio ≈0.2774 / 0.1160. The monotonic rescale hold did not fire. |Spearman| stayed below 0.995. Pair inversion stayed above 0.01 and below 0.99. Live maxdiff versus every sealed series stayed above 0.
- Size-form Spearman versus sealed crackle, snap, jerk, accel, max-share, median-gap, size dispersion, size skew, last-to-mean, the sealed half-window ratios, sealed level-coupling, sealed body-coupling, sealed open-step coupling, and the sealed lag memories stayed below 0.995. Closest named neighbor is sealed range coupling on EURUSD at ≈0.4930.

## Mechanism
- Live series：sign(window close displacement) × Pearson of look-window absolute tick-volume changes with the later-bar high step, mapped to `(corr+1)/2`.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Each finite pair is `|Δtv[j]|` with `|high[j] − high[j−1]|`. Drop non-finite pairs. Require at least 4 finite pairs. Skip if either side std ≤1e-12.
- Sealed #1215 is open-step coupling. Sealed #1213 is body-coupling. Sealed #1211 is level-coupling. Sealed #1209 is lag-7. Sealed #1208 is lag-6. Sealed #1206 is lag-5. Sealed #1140 is lag-4. Sealed #1137 is lag-3. Sealed #1136 is lag-2. Sealed change-size memory is lag-1. Sealed range coupling, wick coupling, and close-step coupling already exist. The high-step series is not a rescale of those series on this line. Live high-step versus sealed #1215 open-step maxdiff ≈0.4359 / 0.5082. Live high-step versus sealed close-step coupling maxdiff ≈0.4555 / 0.4894. Live high-step versus sealed range coupling maxdiff ≈0.4488 / 0.4830. None is a reprint.
- Level is the rolling mean of that coupling. Floor 0.63.
- `compute_tvachsc_z_level` pairs `|Δtv[j]|` with `|high[j] − high[j−1]|` and maps the correlation to (corr+1)/2, then signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD, at min_children=8 and at screen min_children=4. Geometry assert GEOM_OK. Modes TvachscFail / TvachscClear / TvachscBoth.
- H1 look=24 is finite. H4 look=12 is also finite for this class. H4 look=12 is the tight case: look-1=11 changes, and this pairing forms 11 pairs, above the min 4 finite pairs. Recheck H4 finite EURUSD n=2137, XAUUSD n=2232.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud H1 probe min_children=8.
- EURUSD H1：n=8295, median ≈0.6338, std ≈0.1157, IQR ≈0.1665, near-median share ≈0.070. Not nearly constant. p10 ≈0.4992, p90 ≈0.8031.
- XAUUSD H1：n=8285, median ≈0.6203, std ≈0.1047, IQR ≈0.1474, near-median share ≈0.060. Not nearly constant. p10 ≈0.4896, p90 ≈0.7570.
- Probe versus generated maxdiff 0 on both books at min_children=8 and at screen min_children=4. Sealed #1215 open-step rebuild maxdiff 0. Sealed #1213 body-coupling rebuild maxdiff 0. Sealed #1211 level-coupling rebuild maxdiff 0. Sealed #1209 lag-7 rebuild maxdiff 0. Sealed #1208 lag-6 rebuild maxdiff 0. Sealed #1206 lag-5 rebuild maxdiff 0. Sealed #1140 lag-4 rebuild maxdiff 0. Live level differs from sealed open-step, body-coupling, level-coupling, range coupling, wick coupling, close-step coupling, lag-7, lag-6, lag-5, lag-4, lag-3, lag-2, change-size memory, sealed #1204 std-ratio, and sealed #1194 max-ratio. H4 look=12 is finite, EURUSD n=2137, XAUUSD n=2232.

## Neighbor gates
Cloud H1 Spearman, min_children=8. Hold if nearly constant, monotonic rescale Spearman ≥0.995 with pair inversion ≤0.01, |Spearman| ≥0.995, near-perfect inverse, near complement, live maxdiff versus a sealed series is 0, or pair inversion ≤0.01 or ≥0.99. The hold did not fire against sealed #1215 open-step, sealed #1213 body-coupling, sealed #1211 level-coupling, sealed range coupling, sealed wick coupling, sealed close-step coupling, sealed #1209 lag-7, sealed #1208 lag-6, sealed #1206 lag-5, sealed #1140 lag-4, sealed #1137 lag-3, sealed #1136 lag-2, sealed change-size memory, sealed #1204 std-ratio, sealed #1202 MAD-ratio, sealed #1200 IQR-ratio, sealed #1198 min-ratio, sealed #1196 median-ratio, sealed #1194 max-ratio, sealed #1192 size-ratio, sealed #1144 late-share, sealed #1175 time-centroid, sealed #1190 post-peak-share, sealed isolation, contrast, margin, switch, sign, separation, held #1178 order, or held pop.
- sealed #1215 open-step coupling ≈0.3815 / 0.3261, inversion ≈0.3717 / 0.3885, maxdiff ≈0.4359 / 0.5082
- sealed #1213 body-coupling ≈0.4370 / 0.3184, inversion ≈0.3462 / 0.3910, maxdiff ≈0.4514 / 0.4894
- sealed #1211 level-coupling ≈0.4446 / 0.3901, inversion ≈0.3461 / 0.3687, maxdiff ≈0.4378 / 0.5071
- sealed volume-change-range-coupling ≈0.4930 / 0.4016, inversion ≈0.3258 / 0.3616, maxdiff ≈0.4488 / 0.4830
- sealed volume-change-wick-coupling ≈0.2691 / 0.2331, inversion ≈0.4092 / 0.4210, maxdiff ≈0.4032 / 0.5201
- sealed tick-volume-change-close-step-coupling ≈0.4516 / 0.3351, inversion ≈0.3407 / 0.3853, maxdiff ≈0.4555 / 0.4894
- sealed #1209 lag-7 ≈−0.1036 / −0.0990, inversion ≈0.5345 / 0.5331, maxdiff ≈0.5797 / 0.5646
- sealed #1208 lag-6 ≈−0.0388 / 0.0235, inversion ≈0.5127 / 0.4923, maxdiff ≈0.5181 / 0.6555
- sealed #1206 lag-5 ≈−0.1047 / −0.1151, inversion ≈0.5351 / 0.5390
- sealed #1140 lag-4 ≈−0.0459 / −0.0639, inversion ≈0.5155 / 0.5223
- sealed #1137 lag-3 ≈0.1709 / −0.1127, inversion ≈0.4436 / 0.5375
- sealed #1136 lag-2 ≈0.1872 / 0.1247, inversion ≈0.4365 / 0.4585
- sealed change-size memory ≈0.4031 / 0.3109, inversion ≈0.3634 / 0.3937, maxdiff ≈0.4315 / 0.4209
- sealed #1204 std-ratio ≈0.2892 / 0.1097, inversion ≈0.4035 / 0.4637
- sealed #1202 MAD-ratio ≈0.1623 / 0.0695, inversion ≈0.4454 / 0.4770
- sealed #1200 IQR-ratio ≈0.2083 / 0.0876, inversion ≈0.4301 / 0.4711
- sealed #1198 min-ratio ≈0.0685 / 0.0216, inversion ≈0.4773 / 0.4926
- sealed #1194 max-ratio ≈0.2774 / 0.1160, inversion ≈0.4075 / 0.4618
- sealed #1144 late-share ≈0.0496 / 0.0500, inversion ≈0.4837 / 0.4836
- sealed #1175 time-centroid ≈0.0447 / 0.0455, inversion ≈0.4854 / 0.4850
- held #1178 order ≈0.0366 / 0.0018, inversion ≈0.4881 / 0.4991
- held pop share ≈−0.0750 / −0.1121, inversion ≈0.5258 / 0.5380
- sealed max-share ≈0.4103
- sealed size skew on EURUSD ≈0.4164

SHARE_HOLD false. NAMED_HOLD false. SEALED_SIZE_HOLD false. IDENTITY_HOLD false. HIGH_STEP_COUPLING_HOLD false. HIGH_STEP_COUPLING_REPRINT_HOLD false. HIGH_STEP_COUPLING_GEOMETRY_HOLD false. SURVIVOR. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series. The closest named neighbor by absolute Spearman is sealed range coupling on EURUSD at ≈0.4930. XAUUSD closest is sealed range coupling at ≈0.4016, then sealed #1211 level-coupling at ≈0.3901. That stays below the 0.995 hold gate, and the pair inversion stays above 0.01 and below 0.99.

Screen resample min_children=4 reprint, not the identity gate: versus sealed range coupling ≈0.4920 / 0.4030. Versus sealed #1215 open-step ≈0.3783 / 0.3233. Versus sealed #1213 ≈0.4394 / 0.3205. Versus sealed #1211 ≈0.4454 / 0.3919. Versus close-step coupling ≈0.4489 / 0.3350. Versus wick coupling ≈0.2686 / 0.2318. Versus sealed #1209 ≈−0.1039 / −0.0989. Versus sealed change-size memory ≈0.4058 / 0.3108. Versus sealed #1204 ≈0.2862 / 0.1075. Versus sealed #1194 ≈0.2746 / 0.1145. Holds still did not fire. EURUSD screen median ≈0.6339. XAUUSD screen median ≈0.6201.

## Cloud screen
Cloud screen is not the seal. Source `local_npz_cache_force_fetch_false`.
Cloud prescreen hits 0/6. EURUSD H1 Fail n_is=121 e_is=−0.0741；Clear n_is=37 e_is=−0.5359；Both n_is=127 e_is=−0.0703. XAUUSD H1 Fail n_is=100 e_is=−0.2668；Clear n_is=21 e_is=+0.1540；Both n_is=107 e_is=−0.1951. No cell has n_is≥50 and e_is>0, so the full 24 stayed closed. XAUUSD Clear has e_is>0 but n_is=21, below 50.
`THICK_EDGE_TVACHSCHTF_PRESCREEN_FAIL`. Pass 0/6. Declared 24.
Best scanned nonpass proxy is about 0.0316%/day on `XAUUSD-TVACHSCHTF-H1-TvachscBoth-L24-M2-R48-TS48`, n_is=107, e_is=−0.1951, e_oos=+0.0901, not admitted, below 0.611%/day.
Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.
Cloud log `research/evidence/_tvachsc_screen_run.log` left uncommitted. Probe `lib/a6research/scripts/_probe_tvachsc.py` left uncommitted. Recheck `lib/a6research/scripts/_tmp_recheck_tvachsc.py` left uncommitted. Precheck `lib/a6research/scripts/_tmp_precheck_next_tvac.py` left uncommitted. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_high_step_coupling_htf_2026_12_12/`.
Cloud screen SHA `01e4b4c9726823cc42a85141644a11a5c83c88fc`. The following commit records this SHA. The cloud screen is not the seal. The local desk seal is the seal.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD bars sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD bars sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. Public bars were not downloaded. GBPUSD and XAGUSD were not scanned because the prescreen stayed closed.

Runner next family, not opened：`none-high-step-coupling-opened-this-tip`. Lag-8 stays held. Lag-9 and later lags stay closed. Floor-isolation, order, half-window ratios, #1128, and pop stay held. Open-step coupling stays closed.
Cloud screen is not the seal. Do not treat the cloud PRESCREEN_FAIL 0/6 as the seal.
Do not merge. Do not reseal #1215.
Desk is sealing #1216 on the other track. This tip is queued and waiting. This worker did not start a desk seal.
