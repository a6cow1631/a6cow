# tick-volume-abs-change-level-coupling-htf — Track 1 TVACLVC

整理時間：2026-12-12 22:30（香港時間 UTC+8）  
Worker：cloud screen on local cache  
Branch：`cursor/tick-volume-abs-change-level-coupling-htf-3a4a`  
Cloud screen：PRESCREEN_FAIL 0／6. Full 24 not opened.  
Cloud screen SHA `9a39be13ec82942418553033d12cf5cff45144f6`. Cloud screen is not the seal. The local desk seal is the seal.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Geometry is not a daily rate.

## Upstream
- #1209 TVACL7：local seal ZERO_FAMILY_EXHAUSTED 0／24 after local prescreen 1／6. Accepted head `c9dab6fc95456d34d4ea9151f04fd579fcd89897`
- Seal SHA `53513d55b2bfbdddceb383d8440ed6eed57ea895`
- This tip is built from the #1209 head. Merge-base equals that accepted head.
- Lag-8 geometry hold was accepted. Lag-8 was not reopened, screened, pushed, or handed. LOOK_H4 stayed 12. The 4-pair floor stayed. Lag-9 and later lags stay closed. Locked H4 look=12 yields 11 absolute changes, so every lag from 8 upward forms fewer than 4 finite pairs. The lag-memory chain is closed at sealed lag-7.
- Held #1178 is not a base. Floor-isolation and order stay held. Half-window std ratio, MAD ratio, IQR ratio, min ratio, median ratio, max ratio, and size ratio were not reopened. Half-window range ratio stays held as a near-duplicate of sealed max ratio and was not reopened.
- The half-window ratio layer is closed. The peak-trough family stays closed. Twenty-first-diff and later differences stay closed.
- Pop stays held. #1128 stays held.
- Size-skew, kurtosis, and other higher moments stay closed.
- Run and sign-run features stay closed.
- The accepted #1209 runner still names lag-8. That class is a geometry hold and is not this tip. This class is `tick-volume-abs-change-level-coupling-htf`. Identity, geometry, and neighbor gates cleared, including live maxdiff versus sealed lag-7 and the earlier lag memories. This class opened.
- Level coupling is the Pearson of look-window `|Δtv[j]|` with the later-bar tick-volume level `tv[j]`, mapped to `(corr+1)/2`. Level is the rolling mean. Floor 0.73, near the EURUSD median ≈0.7333. It is not a lag memory, not sealed #1209 lag-7, not sealed #1208 lag-6, not sealed #1206 lag-5, not sealed #1140 lag-4, not sealed #1137 lag-3, not sealed #1136 lag-2, and not sealed change-size lag-1 memory. Cloud H1 Spearman versus sealed #1209 ≈−0.0385 / −0.3031. Inversion ≈0.5133 / 0.6023. Versus sealed #1208 ≈−0.0714 / −0.1456. Inversion ≈0.5234 / 0.5487. Versus sealed #1206 ≈−0.1449 / −0.2611. Inversion ≈0.5489 / 0.5880. Versus sealed #1140 ≈−0.1307 / −0.2782. Inversion ≈0.5429 / 0.5939. Versus sealed #1137 ≈0.2320 / −0.2843. Inversion ≈0.4234 / 0.5948. Versus sealed #1136 ≈0.4863 / 0.3458. Inversion ≈0.3342 / 0.3844. Versus sealed change-size memory ≈0.6291 / 0.6866. Inversion ≈0.2766 / 0.2541. Versus sealed #1204 std-ratio ≈0.5535 / 0.2831. Inversion ≈0.3065 / 0.4057. Versus sealed #1194 max-ratio ≈0.5454 / 0.2985. Inversion ≈0.3094 / 0.4005. The monotonic rescale hold did not fire. |Spearman| stayed below 0.995. Pair inversion stayed above 0.01 and below 0.99. Live maxdiff versus every sealed lag memory stayed above 0.
- Size-form Spearman versus sealed crackle, snap, jerk, accel, max-share, median-gap, size dispersion, size skew, last-to-mean, the sealed half-window ratios, and the sealed lag memories stayed below 0.995. Closest sealed size form was sealed change-size memory ≈0.6291 / 0.6866.

## Mechanism
- Live series：sign(window close displacement) × Pearson of look-window absolute tick-volume changes with the later-bar tick-volume level, mapped to `(corr+1)/2`.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Each finite pair is `|Δtv[j]|` with `tv[j]`. Drop non-finite pairs. Require at least 4 finite pairs. Skip if either side std ≤1e-12.
- Sealed #1209 is lag-7. Sealed #1208 is lag-6. Sealed #1206 is lag-5. Sealed #1140 is lag-4. Sealed #1137 is lag-3. Sealed #1136 is lag-2. Sealed change-size memory is lag-1. The level-coupling series is not a rescale of those series on this line. Live level-coupling versus sealed lag-7 maxdiff ≈0.5762 / 0.6303. Live level-coupling versus sealed change-size memory maxdiff ≈0.3681 / 0.3742. Neither is a reprint.
- Level is the rolling mean of that coupling. Floor 0.73.
- `compute_tvaclvc_z_level` pairs `|Δtv[j]|` with `tv[j]` and maps the correlation to (corr+1)/2, then signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD, at min_children=8 and at screen min_children=4. Geometry assert GEOM_OK. Modes TvaclvcFail / TvaclvcClear / TvaclvcBoth.
- H1 look=24 is finite. H4 look=12 is also finite for this class. H4 look=12 is the tight case: look-1=11 changes, and this pairing forms 11 pairs, above the min 4 finite pairs. Recheck H4 finite EURUSD n=2137, XAUUSD n=2232.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud H1 probe min_children=8.
- EURUSD H1：n=8295, median ≈0.7333, std ≈0.0954, IQR ≈0.1349, near-median share ≈0.086. Not nearly constant. p10 ≈0.6047, p90 ≈0.8649.
- XAUUSD H1：n=8285, median ≈0.7832, std ≈0.0739, IQR ≈0.1070, near-median share ≈0.096. Not nearly constant. p10 ≈0.6823, p90 ≈0.8737.
- Probe versus generated maxdiff 0 on both books at min_children=8 and at screen min_children=4. Sealed #1209 lag-7 rebuild maxdiff 0. Sealed #1208 lag-6 rebuild maxdiff 0. Sealed #1206 lag-5 rebuild maxdiff 0. Sealed #1140 lag-4 rebuild maxdiff 0. Live level differs from sealed lag-7, lag-6, lag-5, lag-4, lag-3, lag-2, change-size memory, sealed #1204 std-ratio, and sealed #1194 max-ratio. H4 look=12 is finite, EURUSD n=2137, XAUUSD n=2232.

## Neighbor gates
Cloud H1 Spearman, min_children=8. Hold if nearly constant, monotonic rescale Spearman ≥0.995 with pair inversion ≤0.01, |Spearman| ≥0.995, near-perfect inverse, near complement, live maxdiff versus a sealed series is 0, or pair inversion ≤0.01 or ≥0.99. The hold did not fire against sealed #1209 lag-7, sealed #1208 lag-6, sealed #1206 lag-5, sealed #1140 lag-4, sealed #1137 lag-3, sealed #1136 lag-2, sealed change-size memory, sealed #1204 std-ratio, sealed #1202 MAD-ratio, sealed #1200 IQR-ratio, sealed #1198 min-ratio, sealed #1196 median-ratio, sealed #1194 max-ratio, sealed #1192 size-ratio, sealed #1144 late-share, sealed #1175 time-centroid, sealed #1190 post-peak-share, sealed isolation, contrast, margin, switch, sign, separation, held #1178 order, or held pop.
- sealed #1209 lag-7 ≈−0.0385 / −0.3031, inversion ≈0.5133 / 0.6023, maxdiff ≈0.5762 / 0.6303
- sealed #1208 lag-6 ≈−0.0714 / −0.1456, inversion ≈0.5234 / 0.5487, maxdiff ≈0.5391 / 0.6792
- sealed #1206 lag-5 ≈−0.1449 / −0.2611, inversion ≈0.5489 / 0.5880, maxdiff ≈0.5733 / 0.6566
- sealed #1140 lag-4 ≈−0.1307 / −0.2782, inversion ≈0.5429 / 0.5939, maxdiff ≈0.5493 / 0.6216
- sealed #1137 lag-3 ≈0.2320 / −0.2843, inversion ≈0.4234 / 0.5948, maxdiff ≈0.5039 / 0.5515
- sealed #1136 lag-2 ≈0.4863 / 0.3458, inversion ≈0.3342 / 0.3844, maxdiff ≈0.4809 / 0.4914
- sealed change-size memory ≈0.6291 / 0.6866, inversion ≈0.2766 / 0.2541, maxdiff ≈0.3681 / 0.3742
- sealed #1204 std-ratio ≈0.5535 / 0.2831, inversion ≈0.3065 / 0.4057
- sealed #1202 MAD-ratio ≈0.3952 / 0.1876, inversion ≈0.3665 / 0.4373
- sealed #1200 IQR-ratio ≈0.4558 / 0.1933, inversion ≈0.3438 / 0.4355
- sealed #1198 min-ratio ≈0.1807 / 0.0582, inversion ≈0.4400 / 0.4807
- sealed #1194 max-ratio ≈0.5454 / 0.2985, inversion ≈0.3094 / 0.4005
- sealed #1144 late-share ≈0.1827 / 0.1316, inversion ≈0.4387 / 0.4564
- sealed #1175 time-centroid ≈0.1777 / 0.1303, inversion ≈0.4401 / 0.4567
- held #1178 order ≈0.1069 / 0.0890, inversion ≈0.4649 / 0.4704
- held pop share ≈−0.0833 / −0.0525, inversion ≈0.5281 / 0.5180
- sealed max-share ≈0.6471 / 0.4115
- sealed accel size ≈−0.0292 / −0.2558

SHARE_HOLD false. NAMED_HOLD false. SEALED_SIZE_HOLD false. IDENTITY_HOLD false. LEVEL_COUPLING_HOLD false. LEVEL_COUPLING_REPRINT_HOLD false. LEVEL_COUPLING_GEOMETRY_HOLD false. SURVIVOR. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series. The closest named neighbor by absolute Spearman is sealed change-size memory on XAUUSD at ≈0.6866. EURUSD closest is sealed peak-trough contrast at ≈0.6601, then sealed max-share at ≈0.6471, then sealed change-size memory at ≈0.6291. That stays below the 0.995 hold gate, and the pair inversion stays above 0.01 and below 0.99.

Screen resample min_children=4 reprint, not the identity gate: versus sealed #1209 ≈−0.0394 / −0.3020. Versus sealed #1208 ≈−0.0719 / −0.1411. Versus sealed #1206 ≈−0.1441 / −0.2731. Versus sealed #1140 ≈−0.1298 / −0.2744. Versus sealed #1137 ≈0.2330 / −0.2895. Versus sealed #1136 ≈0.4872 / 0.3395. Versus change-size memory ≈0.6291 / 0.6861. Versus sealed #1204 ≈0.5524 / 0.2810. Versus sealed #1194 ≈0.5444 / 0.2964. Holds still did not fire. EURUSD screen median ≈0.7330. XAUUSD screen median ≈0.7833.

## Cloud screen
Cloud screen is not the seal. Source `local_npz_cache_force_fetch_false`.
Cloud prescreen hits 0/6. EURUSD H1 Fail n_is=120 e_is=−0.0971；Clear n_is=39 e_is=−0.2234；Both n_is=128 e_is=−0.0033. XAUUSD H1 Fail n_is=144 e_is=−0.1292；Clear n_is=35 e_is=−0.3506；Both n_is=150 e_is=−0.1903. No cell has n_is≥50 and e_is>0, so the full 24 stayed closed.
`THICK_EDGE_TVACLVCHTF_PRESCREEN_FAIL`. Pass 0/6.
Best scanned nonpass proxy is not admitted. All six scanned proxies are negative. No passer cleared 0.611%/day.
Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.
Cloud log `research/evidence/_tvaclvc_screen_run.log` left uncommitted. Probe `lib/a6research/scripts/_probe_tvaclvc.py` left uncommitted. Recheck `lib/a6research/scripts/_tmp_recheck_tvaclvc.py` left uncommitted. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_level_coupling_htf_2026_12_12/`.
Cloud screen SHA `9a39be13ec82942418553033d12cf5cff45144f6`. The cloud screen is not the seal. The local desk seal is the seal.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD bars sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD bars sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. Public bars were not downloaded.

Runner next family, not opened：`none-lag-memory-chain-closed-at-sealed-lag7`. Lag-8 stays held. Lag-9 and later lags stay closed. Floor-isolation, order, half-window ratios, #1128, and pop stay held.
Do not merge. Cloud screen is not the seal. Do not run the local seal from this cloud screen.
Do not merge #1209, #1208, #1207, or any earlier PR.
Do not reseal #1209, #1208, or #1207.
