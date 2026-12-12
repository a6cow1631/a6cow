# tick-volume-abs-change-mid-step-coupling-htf — Track 1 TVACMSC

整理時間：2026-12-12 23:59（香港時間 UTC+8）  
Worker：local cache · Exness M5  
Branch：`cursor/tick-volume-abs-change-mid-step-coupling-htf-3a4a`  
Cloud screen：`THICK_EDGE_TVACMSCHTF_PRESCREEN_FAIL` 0／6. Full 24 not opened.  
Cloud screen SHA `b9432bc5b08e1f6bb21517a8d96dcafe53a19352`. Cloud screen is not the seal. The local desk seal is the seal. This tip is queued for a later local desk seal.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Geometry is not a daily rate.

## Upstream
- #1220 TVACLSC：local seal PRESCREEN_FAIL 0／6. Accepted head `90a7ace6b1ebaf842d49fec8c8fe363275dd84bd`
- Seal SHA `bb586e49350d7b545e10e812e6c088f57201ed9d`
- This tip is built from the #1220 accepted head. Merge-base versus that head is `90a7ace6b1ebaf842d49fec8c8fe363275dd84bd`.
- #1220 stays unmerged. #1220 was not resealed. Low-step coupling stays closed. High-step coupling stays closed. Open-step coupling stays closed.
- Lag-8 stays held. Lag-9 and later lags stay closed. LOOK_H4 stayed 12. The 4-pair floor stayed. Locked H4 look=12 yields 11 absolute changes, so every lag from 8 upward forms fewer than 4 finite pairs. The lag-memory chain is closed at sealed lag-7.
- Held #1178 is not a base. Floor-isolation and order stay held. Half-window std ratio, MAD ratio, IQR ratio, min ratio, median ratio, max ratio, and size ratio were not reopened. Half-window range ratio stays held.
- The half-window ratio layer is closed. The peak-trough family stays closed. Twenty-first-diff and later differences stay closed.
- Pop stays held. #1128 stays held.
- Size-skew, kurtosis, and other higher moments stay closed.
- Run and sign-run features stay closed.
- Low-step coupling stays closed after #1220. High-step coupling stays closed after #1217. Open-step coupling stays closed after #1215. Body-coupling stays closed after #1213. Level-coupling stays closed after #1211.
- The accepted #1220 runner names no next class: `none-low-step-coupling-opened-this-tip`. This class is `tick-volume-abs-change-mid-step-coupling-htf`. Identity, geometry, and neighbor gates cleared, including live maxdiff versus sealed #1220 low-step, sealed #1217 high-step, sealed #1215 open-step, sealed #1213 body-coupling, sealed #1211 level-coupling, sealed range coupling, sealed wick coupling, sealed close-step coupling, sealed lag-7, and the earlier lag memories. This class opened.
- Mid-step coupling is the Pearson of look-window `|Δtv[j]|` with the later-bar mid step `|0.5*(high[j]+low[j]) − 0.5*(high[j−1]+low[j−1])|`, mapped to `(corr+1)/2`. Level is the rolling mean. Floor 0.64, near the EURUSD median ≈0.6362. It is not a lag memory, not sealed #1220 low-step coupling, not sealed #1217 high-step coupling, not sealed #1215 open-step coupling, not sealed #1213 body-coupling, not sealed #1211 level-coupling, not sealed range coupling, not sealed wick coupling, not sealed close-step coupling, not sealed #1209 lag-7, not sealed #1208 lag-6, not sealed #1206 lag-5, not sealed #1140 lag-4, not sealed #1137 lag-3, not sealed #1136 lag-2, and not sealed change-size lag-1 memory. Cloud H1 Spearman versus sealed #1220 low-step ≈0.6119 / 0.6828. Inversion ≈0.2813 / 0.2502. Versus sealed #1217 high-step ≈0.7070 / 0.6058. Inversion ≈0.2389 / 0.2819. Versus sealed #1215 open-step ≈0.4571 / 0.3902. Inversion ≈0.3433 / 0.3664. Versus sealed close-step coupling ≈0.5722 / 0.5318. Inversion ≈0.2958 / 0.3120. Versus sealed range coupling ≈0.5446 / 0.5381. Versus sealed #1213 ≈0.5547 / 0.5140. Versus sealed #1211 ≈0.5226 / 0.4754. Versus sealed wick coupling ≈0.2075 / 0.1482. Versus sealed #1209 ≈−0.0462 / −0.1101. Versus sealed #1208 ≈−0.0820 / 0.0478. Versus sealed #1206 ≈−0.0684 / −0.1287. Versus sealed #1140 ≈−0.0667 / −0.0619. Versus sealed #1137 ≈0.1309 / −0.1909. Versus sealed #1136 ≈0.2111 / 0.1610. Versus sealed change-size memory ≈0.4618 / 0.3881. Versus sealed #1204 std-ratio ≈0.3150 / 0.2003. Versus sealed #1194 max-ratio ≈0.3071 / 0.1938. The monotonic rescale hold did not fire. |Spearman| stayed below 0.995. Pair inversion stayed above 0.01 and below 0.99. Live maxdiff versus every sealed series stayed above 0.
- Size-form Spearman versus sealed crackle, snap, jerk, accel, max-share, median-gap, size dispersion, size skew, last-to-mean, the sealed half-window ratios, sealed level-coupling, sealed body-coupling, sealed open-step coupling, sealed high-step coupling, sealed low-step coupling, and the sealed lag memories stayed below 0.995. Closest named neighbor is sealed high-step coupling on EURUSD at ≈0.7070, then sealed low-step coupling on XAUUSD at ≈0.6828 and sealed low-step coupling on EURUSD at ≈0.6119.
- Unused pairings prechecked and not opened: close-location, body-share, signed close-step, upper-wick, lower-wick. Close-location sat closer to sealed high-step. Body-share sat closer to sealed body and close-step. Lower wick and upper wick sat closer to sealed wick coupling.

## Mechanism
- Live series：sign(window close displacement) × Pearson of look-window absolute tick-volume changes with the later-bar mid step, mapped to `(corr+1)/2`.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Each finite pair is `|Δtv[j]|` with `|0.5*(high[j]+low[j]) − 0.5*(high[j−1]+low[j−1])|`. Drop non-finite pairs. Require at least 4 finite pairs. Skip if either side std ≤1e-12.
- Sealed #1220 is low-step coupling. Sealed #1217 is high-step coupling. Sealed #1215 is open-step coupling. Sealed #1213 is body-coupling. Sealed #1211 is level-coupling. Sealed #1209 is lag-7. Sealed #1208 is lag-6. Sealed #1206 is lag-5. Sealed #1140 is lag-4. Sealed #1137 is lag-3. Sealed #1136 is lag-2. Sealed change-size memory is lag-1. Sealed range coupling, wick coupling, and close-step coupling already exist. The mid-step series is not a rescale of those series on this line. Live mid-step versus sealed #1220 low-step maxdiff ≈0.3722 / 0.3222. Live mid-step versus sealed #1217 high-step maxdiff ≈0.3234 / 0.4040. Live mid-step versus sealed #1215 open-step maxdiff ≈0.3660 / 0.3786. Live mid-step versus sealed close-step coupling maxdiff ≈0.3954 / 0.4555. Live mid-step versus sealed range coupling maxdiff ≈0.4688 / 0.5079. None is a reprint.
- Level is the rolling mean of that coupling. Floor 0.64.
- `compute_tvacmsc_z_level` pairs `|Δtv[j]|` with the midpoint step and maps the correlation to (corr+1)/2, then signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD, at min_children=8 and at screen min_children=4. Geometry assert GEOM_OK. Modes TvacmscFail / TvacmscClear / TvacmscBoth.
- H1 look=24 is finite. H4 look=12 is also finite for this class. H4 look=12 is the tight case: look-1=11 changes, and this pairing forms 11 pairs, above the min 4 finite pairs. Recheck H4 finite EURUSD n=2137, XAUUSD n=2232.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud H1 probe min_children=8. Source `local_npz_cache_force_fetch_false`.
- EURUSD H1：n=8295, median ≈0.6362, std ≈0.1101, IQR ≈0.1619, near-median share ≈0.066. Not nearly constant. p10 ≈0.4966, p90 ≈0.7844.
- XAUUSD H1：n=8285, median ≈0.6550, std ≈0.1026, IQR ≈0.1513, near-median share ≈0.057. Not nearly constant. p10 ≈0.5182, p90 ≈0.7892.
- Probe versus generated maxdiff 0 on both books at min_children=8 and at screen min_children=4. Sealed #1220 low-step rebuild maxdiff 0. Sealed #1217 high-step rebuild maxdiff 0. Sealed #1215 open-step rebuild maxdiff 0. Sealed #1213 body-coupling rebuild maxdiff 0. Sealed #1211 level-coupling rebuild maxdiff 0. Sealed #1209 lag-7 rebuild maxdiff 0. Sealed #1208 lag-6 rebuild maxdiff 0. Sealed #1206 lag-5 rebuild maxdiff 0. Sealed #1140 lag-4 rebuild maxdiff 0. Live level differs from sealed low-step, high-step, open-step, body-coupling, level-coupling, range coupling, wick coupling, close-step coupling, lag-7, lag-6, lag-5, lag-4, lag-3, lag-2, change-size memory, sealed #1204 std-ratio, and sealed #1194 max-ratio. H4 look=12 is finite, EURUSD n=2137, XAUUSD n=2232.

## Neighbor gates
Cloud H1 Spearman, min_children=8. Hold if nearly constant, monotonic rescale Spearman ≥0.995 with pair inversion ≤0.01, |Spearman| ≥0.995, near-perfect inverse, near complement, live maxdiff versus a sealed series is 0, or pair inversion ≤0.01 or ≥0.99. The hold did not fire against sealed #1220 low-step, sealed #1217 high-step, sealed #1215 open-step, sealed #1213 body-coupling, sealed #1211 level-coupling, sealed range coupling, sealed wick coupling, sealed close-step coupling, sealed #1209 lag-7, sealed #1208 lag-6, sealed #1206 lag-5, sealed #1140 lag-4, sealed #1137 lag-3, sealed #1136 lag-2, sealed change-size memory, sealed #1204 std-ratio, sealed #1202 MAD-ratio, sealed #1200 IQR-ratio, sealed #1198 min-ratio, sealed #1196 median-ratio, sealed #1194 max-ratio, sealed #1192 size-ratio, sealed #1144 late-share, sealed #1175 time-centroid, sealed #1190 post-peak-share, sealed isolation, contrast, margin, switch, sign, separation, held #1178 order, or held pop.
- sealed #1220 low-step coupling ≈0.6119 / 0.6828, inversion ≈0.2813 / 0.2502, maxdiff ≈0.3722 / 0.3222
- sealed #1217 high-step coupling ≈0.7070 / 0.6058, inversion ≈0.2389 / 0.2819, maxdiff ≈0.3234 / 0.4040
- sealed #1215 open-step coupling ≈0.4571 / 0.3902, inversion ≈0.3433 / 0.3664, maxdiff ≈0.3660 / 0.3786
- sealed #1213 body-coupling ≈0.5547 / 0.5140, inversion ≈0.3032 / 0.3190, maxdiff ≈0.3970 / 0.4612
- sealed #1211 level-coupling ≈0.5226 / 0.4754, inversion ≈0.3177 / 0.3366, maxdiff ≈0.4368 / 0.4297
- sealed volume-change-range-coupling ≈0.5446 / 0.5381, inversion ≈0.3085 / 0.3097, maxdiff ≈0.4688 / 0.5079
- sealed volume-change-wick-coupling ≈0.2075 / 0.1482, inversion ≈0.4306 / 0.4496, maxdiff ≈0.4992 / 0.4815
- sealed tick-volume-change-close-step-coupling ≈0.5722 / 0.5318, inversion ≈0.2958 / 0.3120, maxdiff ≈0.3954 / 0.4555
- sealed #1209 lag-7 ≈−0.0462 / −0.1101, inversion ≈0.5158 / 0.5364, maxdiff ≈0.5326 / 0.5591
- sealed #1208 lag-6 ≈−0.0820 / 0.0478, inversion ≈0.5278 / 0.4838, maxdiff ≈0.5248 / 0.6201
- sealed #1206 lag-5 ≈−0.0684 / −0.1287, inversion ≈0.5230 / 0.5437
- sealed #1140 lag-4 ≈−0.0667 / −0.0619, inversion ≈0.5224 / 0.5209
- sealed #1137 lag-3 ≈0.1309 / −0.1909, inversion ≈0.4562 / 0.5642
- sealed #1136 lag-2 ≈0.2111 / 0.1610, inversion ≈0.4289 / 0.4459
- sealed change-size memory ≈0.4618 / 0.3881, inversion ≈0.3425 / 0.3669, maxdiff ≈0.3629 / 0.3790
- sealed #1204 std-ratio ≈0.3150 / 0.2003, inversion ≈0.3937 / 0.4338
- sealed #1202 MAD-ratio ≈0.2141 / 0.1642, inversion ≈0.4279 / 0.4454
- sealed #1200 IQR-ratio ≈0.2549 / 0.1730, inversion ≈0.4142 / 0.4425
- sealed #1198 min-ratio ≈0.1172 / 0.0345, inversion ≈0.4608 / 0.4885
- sealed #1194 max-ratio ≈0.3071 / 0.1938, inversion ≈0.3968 / 0.4360
- sealed #1144 late-share ≈0.0538 / 0.1033, inversion ≈0.4817 / 0.4657
- sealed #1175 time-centroid ≈0.0477 / 0.1025, inversion ≈0.4837 / 0.4659
- held #1178 order ≈0.0652 / 0.0685, inversion ≈0.4787 / 0.4774
- held pop share ≈−0.1029 / −0.0882, inversion ≈0.5341 / 0.5292
- sealed max-share EURUSD ≈0.4463, XAUUSD ≈0.2048
- sealed size skew on EURUSD ≈0.4353

SHARE_HOLD false. NAMED_HOLD false. SEALED_SIZE_HOLD false. IDENTITY_HOLD false. MID_STEP_COUPLING_HOLD false. MID_STEP_COUPLING_REPRINT_HOLD false. MID_STEP_COUPLING_GEOMETRY_HOLD false. SURVIVOR. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series. The closest named neighbor by absolute Spearman is sealed high-step coupling on EURUSD at ≈0.7070. XAUUSD closest is sealed low-step coupling at ≈0.6828. That stays below the 0.995 hold gate, and the pair inversion stays above 0.01 and below 0.99.

Screen resample min_children=4 reprint, not the identity gate: versus sealed #1220 low-step ≈0.6115 / 0.6887. Versus sealed #1217 high-step ≈0.7049 / 0.6006. Versus sealed #1215 open-step ≈0.4547 / 0.3968. Versus sealed #1213 ≈0.5573 / 0.5210. Versus sealed #1211 ≈0.5229 / 0.4789. Versus range coupling ≈0.5429 / 0.5451. Versus close-step coupling ≈0.5707 / 0.5366. Versus wick coupling ≈0.2056 / 0.1522. Versus sealed #1209 ≈−0.0466 / −0.1087. Versus sealed change-size memory ≈0.4641 / 0.3870. Versus sealed #1204 ≈0.3112 / 0.1907. Versus sealed #1194 ≈0.3036 / 0.1854. Holds still did not fire. EURUSD screen median ≈0.6354. XAUUSD screen median ≈0.6528.

## Cloud screen
Cloud screen is not the seal. Source `local_npz_cache_force_fetch_false`.
Cloud prescreen hits 0/6. EURUSD H1 Fail n_is=105 e_is=−0.1529；Clear n_is=32 e_is=−0.4417；Both n_is=115 e_is=−0.0723. XAUUSD H1 Fail n_is=121 e_is=−0.0784；Clear n_is=25 e_is=−0.5861；Both n_is=127 e_is=−0.1332. No cell has n_is≥50 and e_is>0, so the full 24 stayed closed. All six e_is are negative.
`THICK_EDGE_TVACMSCHTF_PRESCREEN_FAIL`. Pass 0/6. Declared 24.
Best scanned nonpass proxy is about 0.0287%/day on `XAUUSD-TVACMSCHTF-H1-TvacmscClear-L24-M2-R48-TS48`, n_is=25, e_is=−0.5861, e_oos=+0.4091, not admitted, below 0.611%/day. The cell also missed n_is≥50.
Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.
Cloud log `research/evidence/_tvacmsc_screen_run.log` left uncommitted. Probe `lib/a6research/scripts/_probe_tvacmsc.py` left uncommitted. Recheck `lib/a6research/scripts/_tmp_recheck_tvacmsc.py` left uncommitted. Clone `lib/a6research/scripts/_tmp_clone_tvacmsc.py` left uncommitted. Precheck `lib/a6research/scripts/_tmp_precheck_after_low_step.py` left uncommitted. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_mid_step_coupling_htf_2026_12_12/`.
Cloud screen SHA `b9432bc5b08e1f6bb21517a8d96dcafe53a19352`. The following commit records this SHA. The cloud screen is not the seal. The local desk seal is the seal.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD bars sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD bars sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. Public bars were not downloaded. GBPUSD and XAGUSD were not scanned because the prescreen stayed closed.

Runner next family, not opened：`none-mid-step-coupling-opened-this-tip`. Lag-8 stays held. Lag-9 and later lags stay closed. Floor-isolation, order, half-window ratios, #1128, and pop stay held. Low-step coupling stays closed. High-step coupling stays closed. Open-step coupling stays closed.
Cloud screen is not the seal. Do not treat the cloud PRESCREEN_FAIL 0/6 as the seal.
Do not merge. Do not reseal #1220 or #1217.
Desk is measuring quote-step live H1 maxdiff. This worker did not start a desk seal.
