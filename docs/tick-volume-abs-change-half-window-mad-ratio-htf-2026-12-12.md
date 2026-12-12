# tick-volume-abs-change-half-window-mad-ratio-htf — Track 1 TVACHWMADR

整理時間：2026-12-12 21:20（香港時間 UTC+8）  
Worker：cloud agent · Exness M5 cache  
Branch：`cursor/tick-volume-abs-change-half-window-mad-ratio-htf-3a4a`  
Cloud screen：ZERO_FAMILY_EXHAUSTED 0／24 after prescreen 2／6.  
Cloud screen SHA `496b8850a9f4293203a28a59ba77590a70172db8`. Cloud screen is not the seal. Hand this tip for the local desk seal on DESKTOP-PKSLKH3.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Geometry is not a daily rate.

## Upstream
- #1200 TVACHWIQRR：local seal ZERO_FAMILY_EXHAUSTED 0／24. Accepted head `d394e8df483b7b124476fe6c7ee93d496980c057`
- Seal SHA `4074a67814aca5ffc8bd68ab7b312084faebaa63`
- This tip is built from the #1200 head. Merge-base equals that accepted head.
- Held #1178 is not a base. Floor-isolation and order stay held. Half-window IQR ratio, min ratio, median ratio, max ratio, and size ratio were not reopened.
- The peak-trough family stays closed. Twenty-first-diff and later differences stay closed.
- Pop stays held. #1128 stays held.
- Size-skew, kurtosis, and other higher moments stay closed.
- Run and sign-run features stay closed.
- The accepted #1200 runner still names `tick-volume-abs-change-half-window-mad-ratio-htf`. Identity, geometry, and neighbor gates cleared, so this class opened.
- Half-window MAD ratio is the later-half median absolute deviation of absolute tick-volume changes divided by the earlier-half median absolute deviation. MAD is the median of absolute deviations from that half's median. The split uses the sealed late-share midpoint. A non-positive earlier-half MAD scores 0. Level is the rolling mean. Floor 1.27, near the EURUSD median ≈1.266. It is not sealed #1200 IQR-ratio, not sealed #1198 min-ratio, not sealed #1196 median-ratio, not sealed #1194 max-ratio, and not sealed #1192 size-ratio. Cloud H1 Spearman versus sealed #1200 ≈0.8424 / 0.8546. Inversion ≈0.1711 / 0.1636. Versus sealed #1198 ≈0.0516 / 0.0756. Inversion ≈0.4829 / 0.4750. Versus sealed #1196 ≈0.7134 / 0.7767. Inversion ≈0.2367 / 0.2075. Versus sealed #1194 ≈0.6008 / 0.5760. Inversion ≈0.2868 / 0.2968. Versus sealed #1192 ≈0.7188 / 0.7501. Inversion ≈0.2348 / 0.2213. The monotonic rescale hold did not fire.
- Size-form Spearman versus sealed crackle, snap, jerk, accel, max-share, median-gap, size dispersion, size skew, last-to-mean, and the five sealed half-window ratios stayed below 0.995. Closest sealed size form besides those five half-window ratios was sealed median-gap ≈0.5778 / 0.6012.

## Mechanism
- Live series：sign(window close displacement) × half-window MAD ratio.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Split the finite look-window absolute changes at `len // 2`, the sealed late-share midpoint. Half-window MAD ratio is the later-half MAD divided by the earlier-half MAD. MAD is `median(|x − median(x)|)`. Requires `len(vals) >= 4` and each half at least 2.
- Sealed #1192 is the later-half mean divided by the earlier-half mean. Sealed #1194 is the later-half peak divided by the earlier-half peak. Sealed #1196 is the later-half median divided by the earlier-half median. Sealed #1198 is the later-half trough divided by the earlier-half trough. Sealed #1200 is the later-half IQR divided by the earlier-half IQR. The MAD ratio is not a rescale of those series on this line.
- Level is the rolling mean of that ratio. Floor 1.27.
- `compute_tvachwmadr_z_level` takes that ratio and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD, at min_children=8 and at screen min_children=4. Geometry assert GEOM_OK. Modes TvacHwmadrFail / TvacHwmadrClear / TvacHwmadrBoth.
- H1 look=24 is finite. H4 look=12 is also finite for this class.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud H1 probe min_children=8.
- EURUSD H1：n=8295, median ≈1.2655, std ≈0.4923, IQR ≈0.5189, near-median share ≈0.024. Not nearly constant. p10 ≈0.9068, p90 ≈1.9386.
- XAUUSD H1：n=8285, median ≈1.2546, std ≈0.5062, IQR ≈0.5886, near-median share ≈0.018. Not nearly constant. p10 ≈0.8547, p90 ≈2.0246.
- Probe versus generated maxdiff 0 on both books at min_children=8 and at screen min_children=4. Sealed #1200 IQR-ratio rebuild maxdiff 0. Sealed #1198 min-ratio rebuild maxdiff 0. Sealed #1196 median-ratio rebuild maxdiff 0. Sealed #1194 max-ratio rebuild maxdiff 0. Sealed #1192 size-ratio rebuild maxdiff 0. Live level differs from those sealed series, maxdiff ≈3.55 / 2.52 versus IQR-ratio, ≈44.53 / 45.20 versus min-ratio, ≈1.99 / 2.64 versus median-ratio, ≈12.27 / 8.17 versus max-ratio, and ≈3.26 / 2.41 versus size-ratio. H4 look=12 is finite, EURUSD n=2137, XAUUSD n=2232.

## Neighbor gates
Cloud H1 Spearman, min_children=8. Hold if nearly constant, monotonic rescale Spearman ≥0.995 with pair inversion ≤0.01, |Spearman| ≥0.995, near-perfect inverse, or near complement. The hold did not fire against sealed #1200 IQR-ratio, sealed #1198 min-ratio, sealed #1196 median-ratio, sealed #1194 max-ratio, sealed #1192 size-ratio, sealed #1144 late-share, sealed #1175 time-centroid, sealed #1146 median-time, sealed #1142 peak-lag, sealed #1190 post-peak-share, sealed #1188 isolation, sealed #1186 contrast, sealed #1184 margin, sealed #1181 switch, sealed #1179 sign, sealed #1177 separation, or held #1178 order.
- sealed #1200 IQR-ratio ≈0.8424 / 0.8546, inversion ≈0.1711 / 0.1636
- sealed #1198 min-ratio ≈0.0516 / 0.0756, inversion ≈0.4829 / 0.4750
- sealed #1196 median-ratio ≈0.7134 / 0.7767, inversion ≈0.2367 / 0.2075
- sealed #1194 max-ratio ≈0.6008 / 0.5760, inversion ≈0.2868 / 0.2968
- sealed #1192 size-ratio ≈0.7188 / 0.7501, inversion ≈0.2348 / 0.2213
- sealed #1144 late-share ≈0.6122 / 0.6767, inversion ≈0.2798 / 0.2540
- held early-share ≈−0.6122 / −0.6767, inversion ≈0.7202 / 0.7460. Not a near-perfect inverse.
- sealed #1175 time-centroid ≈0.5968 / 0.6668, inversion ≈0.2854 / 0.2574
- sealed #1146 median-time ≈0.5646 / 0.6208, inversion ≈0.2971 / 0.2762
- sealed #1142 peak-lag ≈0.3569 / 0.4286, inversion ≈0.3784 / 0.3533
- sealed #1190 post-peak-share ≈−0.1887 / −0.2724, inversion ≈0.5632 / 0.5911
- sealed #1143 trough-lag ≈−0.0386 / −0.0840
- sealed last-to-mean ≈0.4712 / 0.5370
- sealed #1188 isolation ≈0.1868 / 0.0073
- sealed #1186 contrast ≈0.3709 / 0.2944
- sealed #1184 margin ≈0.1576 / 0.1184
- sealed #1181 switch ≈−0.0456 / −0.1221
- sealed #1179 sign ≈0.2235 / 0.2320
- sealed #1177 separation ≈0.0166 / −0.0446
- held #1178 order ≈0.2518 / 0.3484
- held pop share ≈−0.0450 / −0.0381
- held volume late-share #1082 ≈0.5476 / 0.6240
- sealed max-share ≈0.3263 / 0.1936
- sealed median-gap ≈0.5778 / 0.6012
- sealed size dispersion ≈0.3502 / 0.2580
- sealed size skew ≈0.3069 / 0.1725
- sealed crackle size ≈0.1350 / 0.0870
- sealed snap size ≈0.1274 / 0.0840
- sealed jerk size ≈0.1275 / 0.0855
- sealed accel size ≈0.1045 / 0.0905

SHARE_HOLD false. NAMED_HOLD false. SEALED_SIZE_HOLD false. ABS_IDENTITY_HOLD false. MAD_RATIO_HOLD false. SURVIVOR. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.

Screen resample min_children=4 reprint, not the identity gate: versus sealed #1200 ≈0.8424 / 0.8543. Versus sealed #1198 ≈0.0522 / 0.0717. Versus sealed #1196 ≈0.7141 / 0.7765. Versus sealed #1194 ≈0.6003 / 0.5761. Versus sealed #1192 ≈0.7191 / 0.7486. Holds still did not fire. EURUSD screen median ≈1.2656. XAUUSD screen median ≈1.2553.

## Cloud screen
Cloud screen is not the seal. Source `local_npz_cache_force_fetch_false`.
Cloud prescreen hits 2/6. EURUSD H1 Fail n_is=116 e_is=−0.0760；Clear n_is=41 e_is=−0.3443；Both n_is=126 e_is=−0.1922. XAUUSD H1 Fail n_is=110 e_is=+0.1275；Clear n_is=37 e_is=+0.0670；Both n_is=118 e_is=+0.2179. The standing hit rule fired on `XAUUSD-TVACHWMADRHTF-H1-TvacHwmadrFail-L24-M2-R48-TS48` and `XAUUSD-TVACHWMADRHTF-H1-TvacHwmadrBoth-L24-M2-R48-TS48` because n_is≥50 and e_is>0, so the full 24 opened. XAUUSD H1 Clear has e_is>0 but n_is=37, below the count gate.
`THICK_EDGE_TVACHWMADRHTF_ZERO_FAMILY_EXHAUSTED`. Pass 0/24.
Best nonpass proxy ≈0.0672%/day on `XAUUSD-TVACHWMADRHTF-H1-TvacHwmadrClear-L24-M2-R48-TS48`, n_is=37, e_is=+0.0670, e_oos=+0.7188, proxy 0.0006724544546511239, not admitted. No passer cleared 0.611%/day.
Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.
Cloud log `research/evidence/_tvachwmadr_screen_run.log` left uncommitted. Probe `lib/a6research/scripts/_probe_tvachwmadr.py` left uncommitted. Probe log `research/evidence/_tvachwmadr_probe_run.log` left uncommitted. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_half_window_mad_ratio_htf_2026_12_12/`.
Cloud screen SHA `496b8850a9f4293203a28a59ba77590a70172db8`. The cloud screen is not the seal. The local desk seal is the seal.

Runner next family, not opened：`tick-volume-abs-change-half-window-std-ratio-htf`. Half-window std ratio stays unopened. Do not open a class after MAD-ratio. Floor-isolation, order, half-window IQR ratio, half-window min ratio, half-window median ratio, half-window max ratio, half-window size ratio, #1128, and pop stay held.
Do not merge #1200, #1198, #1196, #1194, #1192, or any earlier PR.

## Local screen
Local desk seal on DESKTOP-PKSLKH3. Cloud screen is not the seal.
Identity recheck cleared before the screen. Geometry assert GEOM_OK. Live rolling half-window MAD ratio matches the frozen later-half MAD over earlier-half MAD rebuild, maxdiff 0. Sealed #1200 IQR-ratio, sealed #1198 min-ratio, sealed #1196 median-ratio, sealed #1194 max-ratio, sealed #1192 size-ratio, late-share, peak-lag, post-peak-share, and isolation rebuilds match those sealed modules, maxdiff 0. Live level differs from sealed #1200 IQR-ratio, sealed #1198 min-ratio, sealed #1196 median-ratio, sealed #1194 max-ratio, sealed #1192 size-ratio, late-share, time-centroid, post-peak-share, median-gap, median-time, peak-lag, and isolation. Strategy calls `compute_tvachwmadr_z_level(bars, look)`. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782. Floor 1.27. LOOK_H1=24. LOOK_H4=12.

Local screen H1 resample min_children=4. Seed 1202. EURUSD H1 bars 8344, matching the local min_children=4 resample. EURUSD n=8297, median ≈1.265568, std ≈0.491950, IQR ≈0.518987, near-median ≈0.024587, mean level ≈1.374636. XAUUSD H1 bars 8341. XAUUSD n=8294, median ≈1.255336, std ≈0.510346, IQR ≈0.593218, near-median ≈0.017844, mean level ≈1.372295. Nearly constant did not fire. H4 finite n: EURUSD 2137, XAUUSD 2232. Cloud identity figures used min_children=8 and are not the desk seal. Local min_children=8 reprint matched the cloud identity figures: EURUSD n=8295 median ≈1.265534, XAUUSD n=8285 median ≈1.254635, versus sealed #1200 Spearman ≈0.842443 / 0.854627, versus sealed #1198 ≈0.051625 / 0.075621, versus sealed #1196 ≈0.713364 / 0.776677, versus sealed #1194 ≈0.600791 / 0.576020, versus sealed #1192 ≈0.718805 / 0.750058. Local seed 1202 inversion versus sealed #1200 was ≈0.168800 / 0.170050 on that reprint. The handoff inversion figures used the cloud seed and are not the desk seal.

Hold if |Spearman| ≥0.995 or pair inversion ≤0.01 or ≥0.99, or a near-perfect inverse, complement, nearly constant level, or sealed size-form hold. NAMED_HOLDS []. NEIGHBOR_HOLDS []. SEALED_SIZE_HOLDS []. SCREEN_OK True.
- Local H1 versus sealed #1200 IQR-ratio Spearman ≈0.842405 / 0.854308, inversion ≈0.167900 / 0.167300, maxdiff ≈3.548928 / 2.305298.
- Versus sealed #1198 min-ratio ≈0.052202 / 0.071703, inversion ≈0.485950 / 0.483850, maxdiff ≈44.531308 / 45.201049.
- Versus sealed #1196 median-ratio ≈0.714062 / 0.776539, inversion ≈0.235450 / 0.205800, maxdiff ≈1.989147 / 3.071531.
- Versus sealed #1194 max-ratio ≈0.600339 / 0.576096, inversion ≈0.283700 / 0.293650, maxdiff ≈12.837064 / 8.171700.
- Versus sealed #1192 size-ratio ≈0.719148 / 0.748584, inversion ≈0.231950 / 0.218950, maxdiff ≈3.471135 / 2.491021.
- Versus sealed #1144 late-share ≈0.612826 / 0.676427, inversion ≈0.276400 / 0.251600. Versus held early-share ≈−0.612826 / −0.676427, inversion ≈0.723600 / 0.748400. Not a near-perfect inverse.
- Versus sealed #1175 time-centroid ≈0.597419 / 0.666373, inversion ≈0.285600 / 0.255700. Versus sealed #1146 median-time ≈0.565636 / 0.620212.
- Versus sealed #1190 post-peak-share ≈−0.186578 / −0.270274, inversion ≈0.559000 / 0.590650. Versus sealed #1142 peak-lag ≈0.354701 / 0.427406.
- Versus sealed #1188 isolation ≈0.184620 / 0.007125. Versus sealed #1186 contrast ≈0.370905 / 0.295416. Versus sealed #1184 margin ≈0.157698 / 0.116563. Versus sealed #1181 switch ≈−0.053370 / −0.112493. Versus sealed #1179 sign ≈0.219571 / 0.229938. Versus sealed #1177 separation ≈0.016188 / −0.042680. Versus held #1178 order ≈0.250634 / 0.346175, inversion ≈0.420855 / 0.394634.
- Versus sealed trough-lag ≈−0.038814 / −0.081933. Versus sealed last-to-mean ≈0.471666 / 0.535169. Versus held pop share ≈−0.046915 / −0.043566. Versus held volume late-share #1082 ≈0.548288 / 0.628050. Closest sealed size form besides the five sealed half-window ratios was median-gap ≈0.577925 / 0.599874, inversion ≈0.289850 / 0.281500. Max-share ≈0.326131 / 0.193222. Size dispersion ≈0.350301 / 0.257356. Size skew ≈0.306834 / 0.173048. Crackle ≈0.075462 / 0.000166. Snap ≈0.002584 / 0.105627. Jerk ≈0.041526 / 0.070376. Accel ≈0.029145 / −0.024777.
- Half-window std ratio was not rebuilt and stays unopened.

Complements stayed inside the gates. The monotonic rescale hold did not fire.

Local prescreen hits **2／6**. EURUSD H1 Fail n_is=116 e_is=−0.0760；Clear n_is=41 e_is=−0.3443；Both n_is=126 e_is=−0.1922. XAUUSD H1 Fail n_is=110 e_is=+0.1275；Clear n_is=37 e_is=+0.0670；Both n_is=118 e_is=+0.2179. The standing hit rule fired on `XAUUSD-TVACHWMADRHTF-H1-TvacHwmadrFail-L24-M2-R48-TS48` and `XAUUSD-TVACHWMADRHTF-H1-TvacHwmadrBoth-L24-M2-R48-TS48` because n_is≥50 and e_is>0, so the full 24 opened. XAUUSD H1 Clear has e_is>0 but n_is=37, below the count gate. The local cell counts matched the cloud prescreen figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status：`THICK_EDGE_TVACHWMADRHTF_ZERO_FAMILY_EXHAUSTED` **0／24**. Declared 24. Best nonpass proxy ≈**0.0672%/day** on `XAUUSD-TVACHWMADRHTF-H1-TvacHwmadrClear-L24-M2-R48-TS48`, n_is=37, e_is=+0.0670, e_oos=+0.7188, proxy 0.0006724544546511239, not admitted. The hard screen rejected that cell for n_is=37 and IS≪OOS. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_tvachwmadr_seal_run.log`. Local recheck log `research/evidence/_tvachwmadr_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_half_window_mad_ratio_htf_2026_12_12/`. Local screen finished 2026-12-12 21:23 HKT.

Runner next family, not opened：`tick-volume-abs-change-half-window-std-ratio-htf`. Half-window std ratio stays unopened. Floor-isolation, order, half-window IQR ratio, half-window min ratio, half-window median ratio, half-window max ratio, half-window size ratio, #1128, and pop stay held.
Local seal commit 4bae1d493f7fe6d9c57870e14e0b81f47f20f7ec. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal. Half-window std ratio stays unopened.
Do not merge #1202, #1201, #1200, #1199, #1198, #1196, #1194, #1192, or any earlier PR.
