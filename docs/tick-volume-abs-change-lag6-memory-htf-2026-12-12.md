# tick-volume-abs-change-lag6-memory-htf — Track 1 TVACL6

整理時間：2026-12-12 22:03（香港時間 UTC+8）  
Worker：local desk seal on DESKTOP-PKSLKH3 · Exness M5 cache  
Branch：`cursor/tick-volume-abs-change-lag6-memory-htf-3a4a`  
Local screen：PRESCREEN_FAIL 0／6. Full 24 not opened.  
Cloud screen SHA `5820f47c3434e927b5b796ac98522e55b14aef9d`. Cloud screen is not the seal. The local desk seal is the seal.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Geometry is not a daily rate.

## Upstream
- #1206 TVACL5：local seal PRESCREEN_FAIL 0／6. Accepted head `dfd8a5624c00b2cd01fcbb3606f2fe875a69ca32`
- Seal SHA `31c8686890d54768665dcee88c1be58008a6372c`
- This tip is built from the #1206 head. Merge-base equals that accepted head.
- Held #1178 is not a base. Floor-isolation and order stay held. Half-window std ratio, MAD ratio, IQR ratio, min ratio, median ratio, max ratio, and size ratio were not reopened. Half-window range ratio stays held as a near-duplicate of sealed max ratio and was not reopened.
- The half-window ratio layer is closed. The peak-trough family stays closed. Twenty-first-diff and later differences stay closed.
- Pop stays held. #1128 stays held.
- Size-skew, kurtosis, and other higher moments stay closed.
- Run and sign-run features stay closed.
- The accepted #1206 runner names `tick-volume-abs-change-lag6-memory-htf`. Identity, geometry, and neighbor gates cleared, including live maxdiff versus sealed lag-5 and the earlier lag memories. The lag-step reprint hold did not fire. This class opened.
- Lag-6 memory is the Pearson of look-window `|Δtv[j]|` with `|Δtv[j-6]|`, mapped to `(corr+1)/2`. Level is the rolling mean. Floor 0.49, near the EURUSD median ≈0.4896. It is not sealed #1206 lag-5, not sealed #1140 lag-4, not sealed #1137 lag-3, not sealed #1136 lag-2, and not sealed change-size lag-1 memory. Cloud H1 Spearman versus sealed #1206 ≈0.0031 / 0.4405. Inversion ≈0.4990 / 0.3496. Versus sealed #1140 ≈−0.0163 / 0.2696. Inversion ≈0.5056 / 0.4080. Versus sealed #1137 ≈0.0359 / 0.0260. Inversion ≈0.4887 / 0.4893. Versus sealed #1136 ≈−0.2072 / −0.1139. Inversion ≈0.5695 / 0.5385. Versus sealed change-size memory ≈−0.2819 / −0.1063. Inversion ≈0.5963 / 0.5369. Versus sealed #1204 std-ratio ≈−0.0654 / 0.1453. Inversion ≈0.5215 / 0.4507. Versus sealed #1194 max-ratio ≈−0.0505 / 0.1391. Inversion ≈0.5165 / 0.4531. The monotonic rescale hold did not fire. |Spearman| stayed below 0.995. Pair inversion stayed above 0.01.
- Size-form Spearman versus sealed crackle, snap, jerk, accel, max-share, median-gap, size dispersion, size skew, last-to-mean, the sealed half-window ratios, and the sealed lag memories stayed below 0.995. Closest sealed size form was sealed change-size memory ≈−0.2819 / −0.1063.

## Mechanism
- Live series：sign(window close displacement) × lag-6 Pearson of look-window absolute tick-volume changes, mapped to `(corr+1)/2`.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Memory is the Pearson of `|Δtv[j]|` with `|Δtv[j−6]|`. Drop non-finite pairs. Require at least 8 changes and 4 finite pairs. Skip if either side std ≤1e-12.
- Sealed #1206 is lag-5. Sealed #1140 is lag-4. Sealed #1137 is lag-3. Sealed #1136 is lag-2. Sealed change-size memory is lag-1. Held lag-1 memory is that same sealed lag-1 series. The lag-6 series is not a rescale of those series on this line. Live lag-6 versus sealed lag-5 maxdiff ≈0.3618 / 0.3259. Live lag-6 versus sealed lag-5 shifted by one bar maxdiff ≈0.3662 / 0.3338. Neither is a reprint.
- Level is the rolling mean of that lag-6 memory. Floor 0.49.
- `compute_tvacl6_z_level` correlates `arr[:-6]` with `arr[6:]` and maps the correlation to (corr+1)/2, then signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD, at min_children=8 and at screen min_children=4. Geometry assert GEOM_OK. Modes Tvacl6Fail / Tvacl6Clear / Tvacl6Both.
- H1 look=24 is finite. H4 look=12 is also finite for this class. H4 look=12 is expected to stay finite: look-1=11 changes, lag-6 leaves 5 pairs, min 4 finite pairs.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud H1 probe min_children=8.
- EURUSD H1：n=8295, median ≈0.4896, std ≈0.0754, IQR ≈0.1028, near-median share ≈0.110. Not nearly constant. p10 ≈0.4051, p90 ≈0.6002.
- XAUUSD H1：n=8285, median ≈0.3973, std ≈0.0873, IQR ≈0.1156, near-median share ≈0.092. Not nearly constant. p10 ≈0.2975, p90 ≈0.5181.
- Probe versus generated maxdiff 0 on both books at min_children=8 and at screen min_children=4. Sealed #1206 lag-5 rebuild maxdiff 0. Sealed #1140 lag-4 rebuild maxdiff 0. Live level differs from sealed lag-5, maxdiff ≈0.362 / 0.326. Live level also differs from sealed lag-4, lag-3, lag-2, change-size memory, sealed #1204 std-ratio, and sealed #1194 max-ratio. H4 look=12 is finite, EURUSD n=2137, XAUUSD n=2232.

## Neighbor gates
Cloud H1 Spearman, min_children=8. Hold if nearly constant, monotonic rescale Spearman ≥0.995 with pair inversion ≤0.01, |Spearman| ≥0.995, near-perfect inverse, near complement, live maxdiff versus sealed lag-5 ≤1e-12, or lag-6 equals lag-5 shifted by one bar. The hold did not fire against sealed #1206 lag-5, sealed #1140 lag-4, sealed #1137 lag-3, sealed #1136 lag-2, sealed change-size memory, sealed #1204 std-ratio, sealed #1202 MAD-ratio, sealed #1200 IQR-ratio, sealed #1198 min-ratio, sealed #1196 median-ratio, sealed #1194 max-ratio, sealed #1192 size-ratio, sealed #1144 late-share, sealed #1175 time-centroid, sealed #1190 post-peak-share, sealed isolation, contrast, margin, switch, sign, separation, held #1178 order, or held pop.
- sealed #1206 lag-5 ≈0.0031 / 0.4405, inversion ≈0.4990 / 0.3496, maxdiff ≈0.3618 / 0.3259
- sealed #1140 lag-4 ≈−0.0163 / 0.2696, inversion ≈0.5056 / 0.4080, maxdiff ≈0.4363 / 0.5147
- sealed #1137 lag-3 ≈0.0359 / 0.0260, inversion ≈0.4887 / 0.4893, maxdiff ≈0.3524 / 0.3640
- sealed #1136 lag-2 ≈−0.2072 / −0.1139, inversion ≈0.5695 / 0.5385, maxdiff ≈0.3900 / 0.4657
- sealed change-size memory ≈−0.2819 / −0.1063, inversion ≈0.5963 / 0.5369, maxdiff ≈0.4234 / 0.6028
- sealed #1204 std-ratio ≈−0.0654 / 0.1453, inversion ≈0.5215 / 0.4507
- sealed #1202 MAD-ratio ≈−0.0334 / 0.1255, inversion ≈0.5109 / 0.4565
- sealed #1200 IQR-ratio ≈−0.0248 / 0.1328, inversion ≈0.5082 / 0.4541
- sealed #1194 max-ratio ≈−0.0505 / 0.1391, inversion ≈0.5165 / 0.4531
- sealed #1144 late-share ≈0.0012 / 0.0425, inversion ≈0.5000 / 0.4853
- sealed #1175 time-centroid ≈0.0050 / 0.0421, inversion ≈0.4987 / 0.4855
- held #1178 order ≈−0.0863 / −0.0060, inversion ≈0.5293 / 0.5021
- held pop share ≈0.0342 / −0.0547, inversion ≈0.4884 / 0.5186
- sealed accel size ≈0.1454 / 0.1209

SHARE_HOLD false. NAMED_HOLD false. SEALED_SIZE_HOLD false. IDENTITY_HOLD false. LAG6_MEMORY_HOLD false. LAG6_REPRINT_HOLD false. SURVIVOR. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series. The closest named neighbor by absolute Spearman is sealed #1206 lag-5 on XAUUSD at ≈0.4405. EURUSD closest is sealed change-size memory at ≈−0.2819. That stays below the 0.995 hold gate, and the pair inversion stays above 0.01.

Screen resample min_children=4 reprint, not the identity gate: versus sealed #1206 ≈0.0032 / 0.4343. Versus sealed #1140 ≈−0.0136 / 0.2692. Versus sealed #1137 ≈0.0356 / 0.0279. Versus sealed #1136 ≈−0.2060 / −0.1089. Versus change-size memory ≈−0.2814 / −0.1036. Versus sealed #1204 ≈−0.0676 / 0.1465. Versus sealed #1194 ≈−0.0525 / 0.1405. Holds still did not fire. EURUSD screen median ≈0.4896. XAUUSD screen median ≈0.3972.

## Cloud screen
Cloud screen is not the seal. Source `local_npz_cache_force_fetch_false`.
Cloud prescreen hits 0/6. EURUSD H1 Fail n_is=116 e_is=−0.0925；Clear n_is=32 e_is=−0.3043；Both n_is=121 e_is=−0.2023. XAUUSD H1 Fail n_is=53 e_is=−0.3454；Clear n_is=14 e_is=−0.1434；Both n_is=55 e_is=−0.3165. No cell has n_is≥50 and e_is>0, so the full 24 stayed closed.
`THICK_EDGE_TVACL6HTF_PRESCREEN_FAIL`. Pass 0/6. Declared 24 stayed closed.
Best nonpass proxy ≈0.0271%/day on `XAUUSD-TVACL6HTF-H1-Tvacl6Both-L24-M2-R48-TS48`, n_is=55, e_is=−0.3165, e_oos=+0.5789, proxy 0.0002707694856131411, not admitted. No passer cleared 0.611%/day.
Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.
Cloud log `research/evidence/_tvacl6_screen_run.log` left uncommitted. Probe `lib/a6research/scripts/_probe_tvacl6.py` left uncommitted. Probe log `research/evidence/_tvacl6_probe_run.log` left uncommitted. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_lag6_memory_htf_2026_12_12/`.
Cloud screen SHA `5820f47c3434e927b5b796ac98522e55b14aef9d`. The cloud screen is not the seal. The local desk seal is the seal.

## Local screen
Local desk seal on DESKTOP-PKSLKH3. Cloud screen is not the seal.
Identity, geometry, and neighbor recheck cleared before the screen. Geometry assert GEOM_OK. Live rolling lag-6 memory matches the frozen lag-6 Pearson rebuild, maxdiff 0 at min_children=8 and at screen min_children=4. Live level differs from sealed #1206 lag-5, sealed #1140 lag-4, sealed #1137 lag-3, sealed #1136 lag-2, sealed change-size memory, sealed #1204 std-ratio, sealed #1202 MAD-ratio, sealed #1200 IQR-ratio, sealed #1198 min-ratio, sealed #1196 median-ratio, sealed #1194 max-ratio, sealed #1192 size-ratio, late-share, time-centroid, post-peak-share, isolation, contrast, margin, switch, sign, separation, accel, held #1178 order, and held pop. Live lag-6 is not sealed lag-5 shifted by one bar. Strategy calls `compute_tvacl6_z_level(bars, look)`. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782. Floor 0.49. LOOK_H1=24. LOOK_H4=12.

Local screen H1 resample min_children=4. Seed 1208. EURUSD H1 bars 8344. EURUSD n=8297, median ≈0.489577, std ≈0.075302, IQR ≈0.102099, near-median ≈0.110763. XAUUSD H1 bars 8341. XAUUSD n=8294, median ≈0.397193, std ≈0.087665, IQR ≈0.115022, near-median ≈0.091753. Nearly constant did not fire. H4 finite n: EURUSD 2137, XAUUSD 2232. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160. Cloud identity figures used min_children=8 and are not the desk seal. Local min_children=8 reprint matched the cloud identity figures within rounding: EURUSD n=8295 median ≈0.489621, XAUUSD n=8285 median ≈0.397287, versus sealed #1206 Spearman ≈0.003136 / 0.440454, versus sealed #1140 ≈−0.016282 / 0.269597, versus sealed #1137 ≈0.035906 / 0.025989, versus sealed #1136 ≈−0.207169 / −0.113898, versus sealed change-size memory ≈−0.281938 / −0.106296, versus sealed #1204 ≈−0.065438 / 0.145268, versus sealed #1194 ≈−0.050547 / 0.139065. Local seed 1208 inversion versus sealed #1206 was ≈0.497400 / 0.354900 on that reprint. The handoff inversion figures used the cloud seed and are not the desk seal.

Hold if live maxdiff is 0 versus a sealed series, or if |Spearman| ≥0.995, or if pair inversion ≤0.01 or ≥0.99, or a near-perfect inverse, complement, nearly constant level, or lag-5 shift-1 reprint. NAMED_HOLDS []. NEIGHBOR_HOLDS []. SEALED_SIZE_HOLDS []. REPRINT_HOLDS []. SCREEN_OK True.
- Local H1 versus sealed #1206 lag-5 Spearman ≈0.003183 / 0.434269, inversion ≈0.496950 / 0.358250, maxdiff ≈0.361759 / 0.325922. That stayed below the 0.995 hold gate, pair inversion stayed above 0.01, and live maxdiff was not 0.
- Versus sealed #1206 lag-5 shifted by one bar, maxdiff ≈0.366238 / 0.333804, Spearman ≈0.001187 / 0.432194, inversion ≈0.498500 / 0.363100. The lag-step reprint hold did not fire.
- Versus sealed #1140 lag-4 ≈−0.013570 / 0.269167, inversion ≈0.498650 / 0.411550, maxdiff ≈0.436291 / 0.514701.
- Versus sealed #1137 lag-3 ≈0.035579 / 0.027879, inversion ≈0.490000 / 0.490750, maxdiff ≈0.352351 / 0.363974.
- Versus sealed #1136 lag-2 ≈−0.206042 / −0.108941, inversion ≈0.564700 / 0.539300, maxdiff ≈0.389966 / 0.465669.
- Versus sealed change-size memory ≈−0.281447 / −0.103568, inversion ≈0.595550 / 0.537400, maxdiff ≈0.423402 / 0.602763.
- Versus sealed #1204 std-ratio ≈−0.067610 / 0.146502, inversion ≈0.522650 / 0.451550, maxdiff ≈15.651412 / 11.405483.
- Versus sealed #1202 MAD-ratio ≈−0.035822 / 0.125529, inversion ≈0.513150 / 0.457100, maxdiff ≈4.097110 / 5.305178.
- Versus sealed #1200 IQR-ratio ≈−0.026998 / 0.132157, inversion ≈0.509550 / 0.450450, maxdiff ≈5.383165 / 4.629287.
- Versus sealed #1194 max-ratio ≈−0.052503 / 0.140466, inversion ≈0.516850 / 0.455100, maxdiff ≈14.222841 / 9.820203.
- Versus sealed #1144 late-share ≈−0.000851 / 0.040875, inversion ≈0.503250 / 0.483550. Versus sealed #1175 time-centroid ≈0.002858 / 0.040534, inversion ≈0.501500 / 0.485100.
- Versus held #1178 order ≈−0.087177 / −0.006161, inversion ≈0.538997 / 0.492542. Versus held pop share ≈0.034279 / −0.052841, inversion ≈0.485515 / 0.516129. Versus sealed accel ≈0.064376 / −0.060675, inversion ≈0.475372 / 0.522562.
- Complements stayed inside the gates. Lag-7 memory was not rebuilt and stays unopened.

The monotonic rescale hold did not fire. The closest named neighbor by absolute Spearman on the screen resample is sealed #1206 lag-5 on XAUUSD at ≈0.434269. EURUSD closest is sealed change-size memory at ≈−0.281447. Spearman stayed below 0.995.

Local prescreen hits **0／6**. EURUSD H1 Fail n_is=116 e_is=−0.0925；Clear n_is=32 e_is=−0.3043；Both n_is=121 e_is=−0.2023. XAUUSD H1 Fail n_is=53 e_is=−0.3454；Clear n_is=14 e_is=−0.1434；Both n_is=55 e_is=−0.3165. No cell has n_is≥50 and e_is>0, so the full 24 stayed closed. The local cell counts matched the cloud prescreen figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status：`THICK_EDGE_TVACL6HTF_PRESCREEN_FAIL` **0／6**. Declared 24 stayed closed. Best nonpass proxy ≈**0.0271%/day** on `XAUUSD-TVACL6HTF-H1-Tvacl6Both-L24-M2-R48-TS48`, n_is=55, e_is=−0.3165, e_oos=+0.5789, proxy 0.0002707694856131411, not admitted. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_tvacl6_seal_run.log`. Local recheck log `research/evidence/_tvacl6_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_lag6_memory_htf_2026_12_12/`. Local screen finished 2026-12-12 22:02 HKT.

Runner next family, not opened：`tick-volume-abs-change-lag7-memory-htf`. Lag-7 memory stays unopened. Floor-isolation, order, half-window ratios, #1128, and pop stay held.
Local seal commit 70ed1e2a22105c25a7202d9af87e5cb0d2ed5fe7. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal. Lag-7 stays unopened.
Do not merge #1207, #1206, #1205, #1204, or any earlier PR.
Do not reseal #1207 or #1206.
