# tick-volume-abs-change-lag7-memory-htf — Track 1 TVACL7

整理時間：2026-12-12 22:12（香港時間 UTC+8）  
Worker：local desk seal on DESKTOP-PKSLKH3 · Exness M5 cache  
Branch：`cursor/tick-volume-abs-change-lag7-memory-htf-3a4a`  
Local screen：ZERO_FAMILY_EXHAUSTED 0／24 after prescreen 1／6.  
Cloud screen SHA `e04d84fab7f6988449b62aa8fe7cd3746c5e2027`. Cloud screen is not the seal. The local desk seal is the seal.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Geometry is not a daily rate.

## Upstream
- #1208 TVACL6：local seal PRESCREEN_FAIL 0／6. Accepted head `aca2311910f6fa9144691b2f69a2dc7fd0f6be16`
- Seal SHA `70ed1e2a22105c25a7202d9af87e5cb0d2ed5fe7`
- This tip is built from the #1208 head. Merge-base equals that accepted head.
- Held #1178 is not a base. Floor-isolation and order stay held. Half-window std ratio, MAD ratio, IQR ratio, min ratio, median ratio, max ratio, and size ratio were not reopened. Half-window range ratio stays held as a near-duplicate of sealed max ratio and was not reopened.
- The half-window ratio layer is closed. The peak-trough family stays closed. Twenty-first-diff and later differences stay closed.
- Pop stays held. #1128 stays held.
- Size-skew, kurtosis, and other higher moments stay closed.
- Run and sign-run features stay closed.
- The accepted #1208 runner names `tick-volume-abs-change-lag7-memory-htf`. Identity, geometry, and neighbor gates cleared, including live maxdiff versus sealed lag-6 and the earlier lag memories. The lag-step reprint hold did not fire. This class opened.
- Lag-7 memory is the Pearson of look-window `|Δtv[j]|` with `|Δtv[j-7]|`, mapped to `(corr+1)/2`. Level is the rolling mean. Floor 0.46, near the EURUSD median ≈0.4592. It is not sealed #1208 lag-6, not sealed #1206 lag-5, not sealed #1140 lag-4, not sealed #1137 lag-3, not sealed #1136 lag-2, and not sealed change-size lag-1 memory. Cloud H1 Spearman versus sealed #1208 ≈−0.0481 / 0.3936. Inversion ≈0.5160 / 0.3627. Versus sealed #1206 ≈−0.0978 / 0.3346. Inversion ≈0.5325 / 0.3864. Versus sealed #1140 ≈−0.1505 / 0.2856. Inversion ≈0.5505 / 0.4038. Versus sealed #1137 ≈−0.0980 / 0.0332. Inversion ≈0.5337 / 0.4880. Versus sealed #1136 ≈−0.0260 / −0.2347. Inversion ≈0.5090 / 0.5794. Versus sealed change-size memory ≈−0.0669 / −0.2789. Inversion ≈0.5224 / 0.5960. Versus sealed #1204 std-ratio ≈−0.0452 / 0.0890. Inversion ≈0.5147 / 0.4716. Versus sealed #1194 max-ratio ≈−0.0450 / 0.0820. Inversion ≈0.5145 / 0.4739. The monotonic rescale hold did not fire. |Spearman| stayed below 0.995. Pair inversion stayed above 0.01 and below 0.99. Live maxdiff versus every sealed lag memory stayed above 0.
- Size-form Spearman versus sealed crackle, snap, jerk, accel, max-share, median-gap, size dispersion, size skew, last-to-mean, the sealed half-window ratios, and the sealed lag memories stayed below 0.995. Closest sealed size form was sealed #1208 lag-6 ≈−0.0481 / 0.3936.

## Mechanism
- Live series：sign(window close displacement) × lag-7 Pearson of look-window absolute tick-volume changes, mapped to `(corr+1)/2`.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Memory is the Pearson of `|Δtv[j]|` with `|Δtv[j−7]|`. Drop non-finite pairs. Require at least 9 changes and 4 finite pairs. Skip if either side std ≤1e-12.
- Sealed #1208 is lag-6. Sealed #1206 is lag-5. Sealed #1140 is lag-4. Sealed #1137 is lag-3. Sealed #1136 is lag-2. Sealed change-size memory is lag-1. Held lag-1 memory is that same sealed lag-1 series. The lag-7 series is not a rescale of those series on this line. Live lag-7 versus sealed lag-6 maxdiff ≈0.4181 / 0.4109. Live lag-7 versus sealed lag-6 shifted by one bar maxdiff ≈0.4261 / 0.4110. Neither is a reprint.
- Level is the rolling mean of that lag-7 memory. Floor 0.46.
- `compute_tvacl7_z_level` correlates `arr[:-7]` with `arr[7:]` and maps the correlation to (corr+1)/2, then signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD, at min_children=8 and at screen min_children=4. Geometry assert GEOM_OK. Modes Tvacl7Fail / Tvacl7Clear / Tvacl7Both.
- H1 look=24 is finite. H4 look=12 is also finite for this class. H4 look=12 is the tight case: look-1=11 changes, lag-7 leaves 4 pairs, equal to the min 4 finite pairs. Recheck H4 finite EURUSD n=2137, XAUUSD n=2232.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud H1 probe min_children=8.
- EURUSD H1：n=8295, median ≈0.4592, std ≈0.0770, IQR ≈0.1046, near-median share ≈0.105. Not nearly constant. p10 ≈0.3703, p90 ≈0.5682.
- XAUUSD H1：n=8285, median ≈0.4325, std ≈0.0742, IQR ≈0.1052, near-median share ≈0.101. Not nearly constant. p10 ≈0.3491, p90 ≈0.5354.
- Probe versus generated maxdiff 0 on both books at min_children=8 and at screen min_children=4. Sealed #1208 lag-6 rebuild maxdiff 0. Sealed #1206 lag-5 rebuild maxdiff 0. Sealed #1140 lag-4 rebuild maxdiff 0. Live level differs from sealed lag-6, maxdiff ≈0.418 / 0.411. Live level also differs from sealed lag-5, lag-4, lag-3, lag-2, change-size memory, sealed #1204 std-ratio, and sealed #1194 max-ratio. H4 look=12 is finite, EURUSD n=2137, XAUUSD n=2232.

## Neighbor gates
Cloud H1 Spearman, min_children=8. Hold if nearly constant, monotonic rescale Spearman ≥0.995 with pair inversion ≤0.01, |Spearman| ≥0.995, near-perfect inverse, near complement, live maxdiff versus a sealed series is 0, pair inversion ≤0.01 or ≥0.99, or lag-7 equals lag-6 shifted by one bar. The hold did not fire against sealed #1208 lag-6, sealed #1206 lag-5, sealed #1140 lag-4, sealed #1137 lag-3, sealed #1136 lag-2, sealed change-size memory, sealed #1204 std-ratio, sealed #1202 MAD-ratio, sealed #1200 IQR-ratio, sealed #1198 min-ratio, sealed #1196 median-ratio, sealed #1194 max-ratio, sealed #1192 size-ratio, sealed #1144 late-share, sealed #1175 time-centroid, sealed #1190 post-peak-share, sealed isolation, contrast, margin, switch, sign, separation, held #1178 order, or held pop.
- sealed #1208 lag-6 ≈−0.0481 / 0.3936, inversion ≈0.5160 / 0.3627, maxdiff ≈0.4181 / 0.4109
- sealed #1208 lag-6 shifted by one bar, maxdiff ≈0.4261 / 0.4110
- sealed #1206 lag-5 ≈−0.0978 / 0.3346, inversion ≈0.5325 / 0.3864, maxdiff ≈0.4925 / 0.2937
- sealed #1140 lag-4 ≈−0.1505 / 0.2856, inversion ≈0.5505 / 0.4038, maxdiff ≈0.3719 / 0.3119
- sealed #1137 lag-3 ≈−0.0980 / 0.0332, inversion ≈0.5337 / 0.4880, maxdiff ≈0.3575 / 0.3771
- sealed #1136 lag-2 ≈−0.0260 / −0.2347, inversion ≈0.5090 / 0.5794, maxdiff ≈0.5085 / 0.4570
- sealed change-size memory ≈−0.0669 / −0.2789, inversion ≈0.5224 / 0.5960, maxdiff ≈0.4224 / 0.4858
- sealed #1204 std-ratio ≈−0.0452 / 0.0890, inversion ≈0.5147 / 0.4716
- sealed #1202 MAD-ratio ≈−0.0013 / 0.0505, inversion ≈0.5004 / 0.4829
- sealed #1200 IQR-ratio ≈−0.0041 / 0.0781, inversion ≈0.5015 / 0.4742
- sealed #1198 min-ratio ≈0.1209 / −0.0326, inversion ≈0.4593 / 0.5108
- sealed #1194 max-ratio ≈−0.0450 / 0.0820, inversion ≈0.5145 / 0.4739
- sealed #1144 late-share ≈0.0220 / 0.0021, inversion ≈0.4924 / 0.4997
- sealed #1175 time-centroid ≈0.0292 / 0.0037, inversion ≈0.4897 / 0.4992
- held #1178 order ≈0.1034 / −0.0282, inversion ≈0.4647 / 0.5095
- held pop share ≈−0.0655 / −0.0510, inversion ≈0.5223 / 0.5170
- sealed accel size ≈−0.0471 / 0.1678

SHARE_HOLD false. NAMED_HOLD false. SEALED_SIZE_HOLD false. IDENTITY_HOLD false. LAG7_MEMORY_HOLD false. LAG7_REPRINT_HOLD false. SURVIVOR. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series. The closest named neighbor by absolute Spearman is sealed #1208 lag-6 on XAUUSD at ≈0.3936. EURUSD closest is sealed #1140 lag-4 at ≈−0.1505. That stays below the 0.995 hold gate, and the pair inversion stays above 0.01 and below 0.99.

Screen resample min_children=4 reprint, not the identity gate: versus sealed #1208 ≈−0.0480 / 0.3992. Versus sealed #1206 ≈−0.0989 / 0.3294. Versus sealed #1140 ≈−0.1523 / 0.2883. Versus sealed #1137 ≈−0.1006 / 0.0377. Versus sealed #1136 ≈−0.0275 / −0.2300. Versus change-size memory ≈−0.0667 / −0.2763. Versus sealed #1204 ≈−0.0433 / 0.0937. Versus sealed #1194 ≈−0.0436 / 0.0868. Holds still did not fire. EURUSD screen median ≈0.4593. XAUUSD screen median ≈0.4323.

## Cloud screen
Cloud screen is not the seal. Source `local_npz_cache_force_fetch_false`.
Cloud prescreen hits 1/6. EURUSD H1 Fail n_is=116 e_is=−0.0363；Clear n_is=34 e_is=−0.3060；Both n_is=120 e_is=−0.0171. XAUUSD H1 Fail n_is=96 e_is=−0.0678；Clear n_is=20 e_is=+0.4505；Both n_is=100 e_is=+0.0136. XAUUSD H1 Both has n_is≥50 and e_is>0, so the full 24 opened.
`THICK_EDGE_TVACL7HTF_ZERO_FAMILY_EXHAUSTED`. Pass 0/24.
Best nonpass proxy ≈0.0202%/day on `XAUUSD-TVACL7HTF-H4-Tvacl7Fail-L12-M1-R18-TS18`, n_is=96, e_is=+0.0723, e_oos=+0.0865, proxy 0.00020223814295538422, not admitted. Fail reason n_is<100. No passer cleared 0.611%/day.
Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.
Cloud log `research/evidence/_tvacl7_screen_run.log` left uncommitted. Probe `lib/a6research/scripts/_probe_tvacl7.py` left uncommitted. Probe log `research/evidence/_tvacl7_probe_run.log` left uncommitted. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_lag7_memory_htf_2026_12_12/`.
Cloud screen SHA `e04d84fab7f6988449b62aa8fe7cd3746c5e2027`. The cloud screen is not the seal. The local desk seal is the seal.

## Local screen
Local desk seal on DESKTOP-PKSLKH3. Cloud screen is not the seal.
Identity, geometry, and neighbor recheck cleared before the screen. Geometry assert GEOM_OK. Live rolling lag-7 memory matches the frozen lag-7 Pearson rebuild, maxdiff 0 at min_children=8 and at screen min_children=4. Live level differs from sealed #1208 lag-6, sealed #1206 lag-5, sealed #1140 lag-4, sealed #1137 lag-3, sealed #1136 lag-2, sealed change-size memory, sealed #1204 std-ratio, sealed #1202 MAD-ratio, sealed #1200 IQR-ratio, sealed #1198 min-ratio, sealed #1196 median-ratio, sealed #1194 max-ratio, sealed #1192 size-ratio, late-share, time-centroid, post-peak-share, isolation, contrast, margin, switch, sign, separation, accel, held #1178 order, and held pop. Live lag-7 is not sealed lag-6 shifted by one bar. Strategy calls `compute_tvacl7_z_level(bars, look)`. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782. Floor 0.46. LOOK_H1=24. LOOK_H4=12.

Local screen H1 resample min_children=4. Seed 1209. EURUSD H1 bars 8344. EURUSD n=8297, median ≈0.459294, std ≈0.077168, IQR ≈0.104774, near-median ≈0.104737. XAUUSD H1 bars 8341. XAUUSD n=8294, median ≈0.432301, std ≈0.074012, IQR ≈0.105243, near-median ≈0.099590. Nearly constant did not fire. H4 finite n: EURUSD 2137, XAUUSD 2232. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160. Cloud identity figures used min_children=8 and are not the desk seal. Local min_children=8 reprint matched the cloud identity figures within rounding: EURUSD n=8295 median ≈0.459229, XAUUSD n=8285 median ≈0.432481, versus sealed #1208 Spearman ≈−0.048146 / 0.393649, versus sealed #1206 ≈−0.097835 / 0.334630, versus sealed #1140 ≈−0.150466 / 0.285622, versus sealed #1137 ≈−0.098006 / 0.033200, versus sealed #1136 ≈−0.025963 / −0.234688, versus sealed change-size memory ≈−0.066906 / −0.278940, versus sealed #1204 ≈−0.045244 / 0.088957, versus sealed #1194 ≈−0.044985 / 0.081964. Local seed 1209 inversion versus sealed #1208 was ≈0.512450 / 0.359750 on that reprint. The handoff inversion figures used the cloud seed and are not the desk seal. Live maxdiff versus sealed #1208 lag-6 was ≈0.418108 / 0.410883. Shift-1 maxdiff versus sealed lag-6 was ≈0.426109 / 0.410986.

Hold if live maxdiff is 0 versus a sealed series, or if |Spearman| ≥0.995, or if pair inversion ≤0.01 or ≥0.99, or a near-perfect inverse, complement, nearly constant level, or lag-6 shift-1 reprint. NAMED_HOLDS []. NEIGHBOR_HOLDS []. SEALED_SIZE_HOLDS []. REPRINT_HOLDS []. SCREEN_OK True.
- Local H1 versus sealed #1208 lag-6 Spearman ≈−0.048028 / 0.399249, inversion ≈0.509650 / 0.360400, maxdiff ≈0.418108 / 0.410883. That stayed below the 0.995 hold gate, pair inversion stayed above 0.01, and live maxdiff was not 0.
- Versus sealed #1208 lag-6 shifted by one bar, maxdiff ≈0.426109 / 0.410986, Spearman ≈−0.048663 / 0.398468, inversion ≈0.509450 / 0.361250. The lag-step reprint hold did not fire.
- Versus sealed #1206 lag-5 ≈−0.098903 / 0.329443, inversion ≈0.533750 / 0.387750, maxdiff ≈0.492519 / 0.293683.
- Versus sealed #1140 lag-4 ≈−0.152285 / 0.288335, inversion ≈0.546450 / 0.405250, maxdiff ≈0.371883 / 0.311897.
- Versus sealed #1137 lag-3 ≈−0.100607 / 0.037674, inversion ≈0.532200 / 0.490350, maxdiff ≈0.357500 / 0.377091.
- Versus sealed #1136 lag-2 ≈−0.027535 / −0.230049, inversion ≈0.510300 / 0.580750, maxdiff ≈0.508479 / 0.435010.
- Versus sealed change-size memory ≈−0.066713 / −0.276276, inversion ≈0.518950 / 0.592600, maxdiff ≈0.422360 / 0.485774.
- Versus sealed #1204 std-ratio ≈−0.043301 / 0.093707, inversion ≈0.511250 / 0.473900, maxdiff ≈15.534698 / 11.443653.
- Versus sealed #1202 MAD-ratio ≈0.001632 / 0.046942, inversion ≈0.496350 / 0.483400, maxdiff ≈4.186577 / 5.284253.
- Versus sealed #1200 IQR-ratio ≈−0.001361 / 0.076528, inversion ≈0.501050 / 0.473600, maxdiff ≈5.575461 / 4.642688.
- Versus sealed #1194 max-ratio ≈−0.043574 / 0.086770, inversion ≈0.511800 / 0.474300, maxdiff ≈14.106127 / 9.857998.
- Versus sealed #1144 late-share ≈0.024023 / 0.002490, inversion ≈0.491800 / 0.498950. Versus sealed #1175 time-centroid ≈0.031357 / 0.003723, inversion ≈0.491800 / 0.499200.
- Versus held #1178 order ≈0.101236 / −0.030099, inversion ≈0.465596 / 0.515267. Versus held pop share ≈−0.068125 / −0.057772, inversion ≈0.518846 / 0.521420. Versus sealed accel ≈−0.119996 / −0.072458, inversion ≈0.543899 / 0.525476.
- Complements stayed inside the gates. Lag-8 memory was not rebuilt and stays unopened.

The monotonic rescale hold did not fire. The closest named neighbor by absolute Spearman on the screen resample is sealed #1208 lag-6 on XAUUSD at ≈0.399249. EURUSD closest is sealed #1140 lag-4 at ≈−0.152285. Spearman stayed below 0.995.

Local prescreen hits **1／6**. EURUSD H1 Fail n_is=116 e_is=−0.0363；Clear n_is=34 e_is=−0.3060；Both n_is=120 e_is=−0.0171. XAUUSD H1 Fail n_is=96 e_is=−0.0678；Clear n_is=20 e_is=+0.4505；Both n_is=100 e_is=+0.0136. XAUUSD H1 Both has n_is≥50 and e_is>0, so the full 24 opened. The local cell counts matched the cloud prescreen figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status：`THICK_EDGE_TVACL7HTF_ZERO_FAMILY_EXHAUSTED` **0／24**. Pass 0/24. Best nonpass proxy ≈**0.0202%/day** on `XAUUSD-TVACL7HTF-H4-Tvacl7Fail-L12-M1-R18-TS18`, n_is=96, e_is=+0.0723, e_oos=+0.0865, proxy 0.00020223814295538422, not admitted. Fail reason n_is<100. No passer cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_tvacl7_seal_run.log`. Local recheck log `research/evidence/_tvacl7_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_lag7_memory_htf_2026_12_12/`. Local screen finished 2026-12-12 22:12 HKT. Public bars were not downloaded.

Runner next family, not opened：`tick-volume-abs-change-lag8-memory-htf`. Lag-8 memory stays unopened. Floor-isolation, order, half-window ratios, #1128, and pop stay held.
Local seal commit 53513d55b2bfbdddceb383d8440ed6eed57ea895. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal. Lag-8 stays unopened.
Do not merge #1208, #1207, #1206, or any earlier PR.
Do not reseal #1208 or #1207.
