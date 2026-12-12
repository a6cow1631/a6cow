# tick-volume-abs-change-open-step-coupling-htf — Track 1 TVACOSC

整理時間：2026-12-12 23:05（香港時間 UTC+8）  
Worker：local cache · Exness M5  
Branch：`cursor/tick-volume-abs-change-open-step-coupling-htf-3a4a`  
Cloud screen：`THICK_EDGE_TVACOSCHTF_PRESCREEN_FAIL` 0／6. Full 24 not opened.  
Cloud screen SHA `3cb02e25612e17f939ee8b3b4b1ae8922023b368`. Cloud screen is not the seal. The local desk seal is the seal.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Geometry is not a daily rate.

## Upstream
- #1213 TVACBC：local seal ZERO_FAMILY_EXHAUSTED 0／24. Accepted head `1e451d347cba337de8b7e22c237bf87c1a45d37e`
- Seal SHA `6e7710125c2e840a95295cffc798888ba22aa534`
- This tip is built from the #1213 head. Merge-base versus that head is `1e451d347cba337de8b7e22c237bf87c1a45d37e`. Merge-base versus accepted #1211 head stayed `a8d92e7d7a12a597fb3326616566771d6ae799e6`. Merge-base versus accepted #1209 head stayed `c9dab6fc95456d34d4ea9151f04fd579fcd89897`.
- Lag-8 stays held. Lag-9 and later lags stay closed. LOOK_H4 stayed 12. The 4-pair floor stayed. Locked H4 look=12 yields 11 absolute changes, so every lag from 8 upward forms fewer than 4 finite pairs. The lag-memory chain is closed at sealed lag-7.
- Held #1178 is not a base. Floor-isolation and order stay held. Half-window std ratio, MAD ratio, IQR ratio, min ratio, median ratio, max ratio, and size ratio were not reopened. Half-window range ratio stays held.
- The half-window ratio layer is closed. The peak-trough family stays closed. Twenty-first-diff and later differences stay closed.
- Pop stays held. #1128 stays held.
- Size-skew, kurtosis, and other higher moments stay closed.
- Run and sign-run features stay closed.
- The accepted #1213 runner names no next class. This class is `tick-volume-abs-change-open-step-coupling-htf`. Identity, geometry, and neighbor gates cleared, including live maxdiff versus sealed #1213 body-coupling, sealed #1211 level-coupling, sealed range coupling, sealed wick coupling, sealed close-step coupling, sealed lag-7, and the earlier lag memories. This class opened.
- Open-step coupling is the Pearson of look-window `|Δtv[j]|` with the later-bar open step `|open[j] − open[j−1]|`, mapped to `(corr+1)/2`. Level is the rolling mean. Floor 0.59, near the EURUSD median ≈0.5891. It is not a lag memory, not sealed #1213 body-coupling, not sealed #1211 level-coupling, not sealed range coupling, not sealed wick coupling, not sealed close-step coupling, not sealed #1209 lag-7, not sealed #1208 lag-6, not sealed #1206 lag-5, not sealed #1140 lag-4, not sealed #1137 lag-3, not sealed #1136 lag-2, and not sealed change-size lag-1 memory. Cloud H1 Spearman versus sealed #1213 ≈0.2026 / 0.1506. Inversion ≈0.4317 / 0.4492. Versus sealed close-step coupling ≈0.2209 / 0.1549. Inversion ≈0.4255 / 0.4477. Versus sealed #1211 ≈0.4134 / 0.3596. Versus sealed range coupling ≈0.2898 / 0.1535. Versus sealed wick coupling ≈0.2926 / 0.0246. Versus sealed #1209 ≈−0.0714 / −0.0572. Versus sealed #1208 ≈−0.1243 / −0.0550. Versus sealed #1206 ≈−0.0953 / −0.0977. Versus sealed #1140 ≈−0.0615 / −0.0291. Versus sealed #1137 ≈0.1205 / −0.1643. Versus sealed #1136 ≈0.3024 / 0.1006. Versus sealed change-size memory ≈0.4555 / 0.4726. Versus sealed #1204 std-ratio ≈0.2346 / 0.0203. Versus sealed #1194 max-ratio ≈0.2129 / 0.0242. The monotonic rescale hold did not fire. |Spearman| stayed below 0.995. Pair inversion stayed above 0.01 and below 0.99. Live maxdiff versus every sealed series stayed above 0.
- Size-form Spearman versus sealed crackle, snap, jerk, accel, max-share, median-gap, size dispersion, size skew, last-to-mean, the sealed half-window ratios, sealed level-coupling, sealed body-coupling, and the sealed lag memories stayed below 0.995. Closest named neighbor is sealed change-size memory on XAUUSD at ≈0.4726.

## Mechanism
- Live series：sign(window close displacement) × Pearson of look-window absolute tick-volume changes with the later-bar open step, mapped to `(corr+1)/2`.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Each finite pair is `|Δtv[j]|` with `|open[j] − open[j−1]|`. Drop non-finite pairs. Require at least 4 finite pairs. Skip if either side std ≤1e-12.
- Sealed #1213 is body-coupling. Sealed #1211 is level-coupling. Sealed #1209 is lag-7. Sealed #1208 is lag-6. Sealed #1206 is lag-5. Sealed #1140 is lag-4. Sealed #1137 is lag-3. Sealed #1136 is lag-2. Sealed change-size memory is lag-1. Sealed range coupling, wick coupling, and close-step coupling already exist. The open-step series is not a rescale of those series on this line. Live open-step versus sealed #1213 maxdiff ≈0.4130 / 0.4845. Live open-step versus sealed close-step coupling maxdiff ≈0.4134 / 0.4835. Neither is a reprint.
- Level is the rolling mean of that coupling. Floor 0.59.
- `compute_tvacosc_z_level` pairs `|Δtv[j]|` with `|open[j] − open[j−1]|` and maps the correlation to (corr+1)/2, then signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD, at min_children=8 and at screen min_children=4. Geometry assert GEOM_OK. Modes TvacoscFail / TvacoscClear / TvacoscBoth.
- H1 look=24 is finite. H4 look=12 is also finite for this class. H4 look=12 is the tight case: look-1=11 changes, and this pairing forms 11 pairs, above the min 4 finite pairs. Recheck H4 finite EURUSD n=2137, XAUUSD n=2232.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud H1 probe min_children=8.
- EURUSD H1：n=8295, median ≈0.5891, std ≈0.0863, IQR ≈0.1207, near-median share ≈0.100. Not nearly constant. p10 ≈0.4781, p90 ≈0.7055.
- XAUUSD H1：n=8285, median ≈0.5989, std ≈0.0932, IQR ≈0.1303, near-median share ≈0.085. Not nearly constant. p10 ≈0.4838, p90 ≈0.7232.
- Probe versus generated maxdiff 0 on both books at min_children=8 and at screen min_children=4. Sealed #1213 body-coupling rebuild maxdiff 0. Sealed #1211 level-coupling rebuild maxdiff 0. Sealed #1209 lag-7 rebuild maxdiff 0. Sealed #1208 lag-6 rebuild maxdiff 0. Sealed #1206 lag-5 rebuild maxdiff 0. Sealed #1140 lag-4 rebuild maxdiff 0. Live level differs from sealed body-coupling, level-coupling, range coupling, wick coupling, close-step coupling, lag-7, lag-6, lag-5, lag-4, lag-3, lag-2, change-size memory, sealed #1204 std-ratio, and sealed #1194 max-ratio. H4 look=12 is finite, EURUSD n=2137, XAUUSD n=2232.

## Neighbor gates
Cloud H1 Spearman, min_children=8. Hold if nearly constant, monotonic rescale Spearman ≥0.995 with pair inversion ≤0.01, |Spearman| ≥0.995, near-perfect inverse, near complement, live maxdiff versus a sealed series is 0, or pair inversion ≤0.01 or ≥0.99. The hold did not fire against sealed #1213 body-coupling, sealed #1211 level-coupling, sealed range coupling, sealed wick coupling, sealed close-step coupling, sealed #1209 lag-7, sealed #1208 lag-6, sealed #1206 lag-5, sealed #1140 lag-4, sealed #1137 lag-3, sealed #1136 lag-2, sealed change-size memory, sealed #1204 std-ratio, sealed #1202 MAD-ratio, sealed #1200 IQR-ratio, sealed #1198 min-ratio, sealed #1196 median-ratio, sealed #1194 max-ratio, sealed #1192 size-ratio, sealed #1144 late-share, sealed #1175 time-centroid, sealed #1190 post-peak-share, sealed isolation, contrast, margin, switch, sign, separation, held #1178 order, or held pop.
- sealed #1213 body-coupling ≈0.2026 / 0.1506, inversion ≈0.4317 / 0.4492, maxdiff ≈0.4130 / 0.4845
- sealed #1211 level-coupling ≈0.4134 / 0.3596, inversion ≈0.3580 / 0.3789, maxdiff ≈0.4407 / 0.4557
- sealed volume-change-range-coupling ≈0.2898 / 0.1535, inversion ≈0.4018 / 0.4489, maxdiff ≈0.5060 / 0.4999
- sealed volume-change-wick-coupling ≈0.2926 / 0.0246, inversion ≈0.4009 / 0.4927, maxdiff ≈0.4864 / 0.4811
- sealed tick-volume-change-close-step-coupling ≈0.2209 / 0.1549, inversion ≈0.4255 / 0.4477, maxdiff ≈0.4134 / 0.4835
- sealed #1209 lag-7 ≈−0.0714 / −0.0572, inversion ≈0.5239 / 0.5195, maxdiff ≈0.4147 / 0.5067
- sealed #1208 lag-6 ≈−0.1243 / −0.0550, inversion ≈0.5417 / 0.5182, maxdiff ≈0.4250 / 0.5444
- sealed #1206 lag-5 ≈−0.0953 / −0.0977, inversion ≈0.5325 / 0.5328
- sealed #1140 lag-4 ≈−0.0615 / −0.0291, inversion ≈0.5206 / 0.5094
- sealed #1137 lag-3 ≈0.1205 / −0.1643, inversion ≈0.4595 / 0.5560
- sealed #1136 lag-2 ≈0.3024 / 0.1006, inversion ≈0.3983 / 0.4667
- sealed change-size memory ≈0.4555 / 0.4726, inversion ≈0.3413 / 0.3370, maxdiff ≈0.3741 / 0.3381
- sealed #1204 std-ratio ≈0.2346 / 0.0203, inversion ≈0.4208 / 0.4934
- sealed #1202 MAD-ratio ≈0.2268 / 0.0175, inversion ≈0.4250 / 0.4942
- sealed #1200 IQR-ratio ≈0.2240 / 0.0180, inversion ≈0.4256 / 0.4941
- sealed #1198 min-ratio ≈0.0411 / 0.0446, inversion ≈0.4860 / 0.4850
- sealed #1194 max-ratio ≈0.2129 / 0.0242, inversion ≈0.4283 / 0.4920
- sealed #1144 late-share ≈0.0430 / −0.0516, inversion ≈0.4859 / 0.5171
- sealed #1175 time-centroid ≈0.0388 / −0.0524, inversion ≈0.4872 / 0.5173
- held #1178 order ≈0.0491 / −0.0126, inversion ≈0.4842 / 0.5043
- held pop share ≈−0.0655 / 0.0088, inversion ≈0.5220 / 0.4977
- sealed max-share ≈0.2312 / 0.0575
- sealed accel size on XAUUSD ≈−0.3348

SHARE_HOLD false. NAMED_HOLD false. SEALED_SIZE_HOLD false. IDENTITY_HOLD false. OPEN_STEP_COUPLING_HOLD false. OPEN_STEP_COUPLING_REPRINT_HOLD false. OPEN_STEP_COUPLING_GEOMETRY_HOLD false. SURVIVOR. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series. The closest named neighbor by absolute Spearman is sealed change-size memory on XAUUSD at ≈0.4726. EURUSD closest is sealed change-size memory at ≈0.4555, then sealed #1211 level-coupling at ≈0.4134. That stays below the 0.995 hold gate, and the pair inversion stays above 0.01 and below 0.99.

Screen resample min_children=4 reprint, not the identity gate: versus sealed change-size memory ≈0.4556 / 0.4698. Versus sealed #1213 ≈0.2042 / 0.1572. Versus sealed #1211 ≈0.4144 / 0.3619. Versus close-step coupling ≈0.2223 / 0.1621. Versus range coupling ≈0.2872 / 0.1617. Versus sealed #1209 ≈−0.0758 / −0.0546. Versus sealed #1208 ≈−0.1271 / −0.0555. Versus sealed #1206 ≈−0.0931 / −0.1016. Versus sealed #1140 ≈−0.0558 / −0.0340. Versus sealed #1204 ≈0.2297 / 0.0146. Versus sealed #1194 ≈0.2091 / 0.0195. Holds still did not fire. EURUSD screen median ≈0.5887. XAUUSD screen median ≈0.5985.

## Cloud screen
Cloud screen is not the seal. Source `local_npz_cache_force_fetch_false`.
Cloud prescreen hits 0/6. EURUSD H1 Fail n_is=115 e_is=−0.0287；Clear n_is=33 e_is=−0.3012；Both n_is=121 e_is=−0.1119. XAUUSD H1 Fail n_is=117 e_is=−0.0344；Clear n_is=27 e_is=0.2559；Both n_is=126 e_is=−0.0077. No cell has n_is≥50 and e_is>0, so the full 24 stayed closed. XAUUSD Clear has e_is>0 but n_is=27, below 50, and e_oos is negative.
`THICK_EDGE_TVACOSCHTF_PRESCREEN_FAIL`. Pass 0/6. Declared 24.
Best scanned nonpass proxy is 0.0. Least-negative scanned OOS proxy is about −0.0056%/day on `XAUUSD-TVACOSCHTF-H1-TvacoscClear-L24-M2-R48-TS48`, n_is=27, e_is=+0.2559, e_oos=−0.0964, not admitted, below 0.611%/day.
Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.
Cloud log `research/evidence/_tvacosc_screen_run.log` left uncommitted. Probe `lib/a6research/scripts/_probe_tvacosc.py` left uncommitted. Recheck `lib/a6research/scripts/_tmp_recheck_tvacosc.py` left uncommitted. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_open_step_coupling_htf_2026_12_12/`.
Cloud screen SHA `3cb02e25612e17f939ee8b3b4b1ae8922023b368`. The following commit records this SHA. The cloud screen is not the seal. The local desk seal is the seal.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD bars sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD bars sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. Public bars were not downloaded. GBPUSD and XAGUSD were not scanned because the prescreen stayed closed.

Runner next family, not opened：`none-open-step-coupling-opened-this-tip`. Lag-8 stays held. Lag-9 and later lags stay closed. Floor-isolation, order, half-window ratios, #1128, and pop stay held.
Cloud screen is not the seal. Do not treat the cloud PRESCREEN_FAIL 0/6 as the seal.
Do not merge #1213, #1214, #1212, #1211, or any earlier PR.
Do not reseal #1213.
