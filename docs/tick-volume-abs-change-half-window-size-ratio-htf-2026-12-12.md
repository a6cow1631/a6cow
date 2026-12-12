# tick-volume-abs-change-half-window-size-ratio-htf — Track 1 TVACHWSR

整理時間：2026-12-12 20:30（香港時間 UTC+8）  
Worker：local desk seal DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-half-window-size-ratio-htf-3a4a`  
Local screen：PRESCREEN_FAIL 0／6. Full 24 stayed closed.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not a seal. The local desk ran the screen and the seal. Geometry is not a daily rate.

## Upstream
- #1190 TVACPPS：local seal ZERO_FAMILY_EXHAUSTED 0／24. Accepted head `4299c1fa6190b2ce777d48b426055cdc45fda25d`
- Seal SHA `e56c356f345e8ca2a81a88a829a77f8737d2bd02`
- This tip is built from the #1190 head. Merge-base equals that accepted head.
- Held #1178 is not a base. Floor-isolation and order stay held. Post-peak-share was not reopened.
- The peak-trough family stays closed. Twenty-first-diff and later differences stay closed.
- Pop stays held. #1128 stays held.
- Size-skew, kurtosis, and other higher moments stay closed.
- Run and sign-run features stay closed.
- The accepted #1190 runner still names `tick-volume-abs-change-half-window-size-ratio-htf`. Identity, geometry, and neighbor gates cleared, so this class opened.
- Half-window size ratio is the later-half mean absolute tick-volume change divided by the earlier-half mean. The split uses the sealed late-share midpoint. A non-positive earlier-half mean scores 0. Level is the rolling mean. Floor 1.16, near the EURUSD median ≈1.156. It is not sealed late-share. Cloud H1 Spearman versus sealed #1144 late-share ≈0.8191 / 0.8624. Inversion ≈0.1701 / 0.1442. The monotonic rescale hold did not fire.
- Size-form Spearman versus sealed crackle, snap, jerk, accel, max-share, median-gap, size dispersion, size skew, and last-to-mean stayed below 0.995. Closest size form was sealed median-gap ≈0.7467 / 0.7242.

## Mechanism
- Live series：sign(window close displacement) × half-window size ratio.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Split the finite look-window absolute changes at `len // 2`, the sealed late-share midpoint. Half-window size ratio is the later-half mean divided by the earlier-half mean.
- Sealed #1144 is the later-half mass share. Equal half counts would make that share a monotonic map of the mean ratio. On the locked H1 look the finite change count is 23, so the halves are unequal and the ratio is not a rescale of late-share.
- Level is the rolling mean of that ratio. Floor 1.16.
- `compute_tvachwsr_z_level` takes that ratio and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD. Geometry assert GEOM_OK. Modes TvacHwsrFail / TvacHwsrClear / TvacHwsrBoth.
- H1 look=24 is finite. H4 look=12 is also finite for this class.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud H1 probe min_children=8.
- EURUSD H1：n=8295, median ≈1.1562, std ≈0.5642, IQR ≈0.4096, near-median share ≈0.026. Not nearly constant. p10 ≈0.8549, p90 ≈1.9231.
- XAUUSD H1：n=8285, median ≈1.1273, std ≈0.5051, IQR ≈0.3760, near-median share ≈0.033. Not nearly constant. p10 ≈0.8375, p90 ≈1.7201.
- Probe versus generated maxdiff 0 on both books at min_children=8. H4 look=12 is finite, EURUSD n=2137, XAUUSD n=2232.

## Neighbor gates
Cloud H1 Spearman, min_children=8. Hold if nearly constant, monotonic rescale Spearman ≥0.995 with pair inversion ≤0.01, |Spearman| ≥0.995, near-perfect inverse, or near complement. The hold did not fire against sealed #1144 late-share, sealed #1175 time-centroid, sealed #1146 median-time, sealed #1142 peak-lag, sealed #1190 post-peak-share, sealed #1188 isolation, sealed #1186 contrast, sealed #1184 margin, sealed #1181 switch, sealed #1179 sign, sealed #1177 separation, or held #1178 order.
- sealed #1144 late-share ≈0.8191 / 0.8624, inversion ≈0.1701 / 0.1442
- held early-share ≈−0.8191 / −0.8624, inversion ≈0.8299 / 0.8558. Not a near-perfect inverse.
- sealed #1175 time-centroid ≈0.8054 / 0.8499, inversion ≈0.1755 / 0.1504
- sealed #1146 median-time ≈0.7633 / 0.8151, inversion ≈0.1951 / 0.1710
- sealed #1142 peak-lag ≈0.5036 / 0.5773, inversion ≈0.3251 / 0.2974
- sealed #1190 post-peak-share ≈−0.2861 / −0.3800, inversion ≈0.5959 / 0.6284
- sealed #1143 trough-lag ≈−0.2358 / −0.1923
- sealed last-to-mean ≈0.6330 / 0.6873
- sealed #1188 isolation ≈0.2251 / 0.0575
- sealed #1186 contrast ≈0.4688 / 0.3522
- sealed #1184 margin ≈0.2498 / 0.1968
- sealed #1181 switch ≈−0.0197 / −0.1401
- sealed #1179 sign ≈0.3985 / 0.3885
- sealed #1177 separation ≈0.0696 / 0.0093
- held #1178 order ≈0.4952 / 0.5212
- held pop share ≈−0.0721 / −0.0483
- held volume late-share #1082 ≈0.7272 / 0.7708
- sealed max-share ≈0.4653 / 0.3214
- sealed median-gap ≈0.7467 / 0.7242
- sealed size dispersion ≈0.4951 / 0.3685
- sealed size skew ≈0.4353 / 0.2989
- sealed crackle size ≈0.1254 / 0.0543
- sealed snap size ≈0.1193 / 0.0510
- sealed jerk size ≈0.1309 / 0.0594
- sealed accel size ≈0.1161 / 0.0705

SHARE_HOLD false. NAMED_HOLD false. SEALED_SIZE_HOLD false. ABS_IDENTITY_HOLD false. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.

## Cloud screen
Cloud screen is not the seal. Source `local_npz_cache_force_fetch_false`.
Cloud prescreen hits 0/6. EURUSD H1 Fail n_is=119 e_is=−0.1060；Clear n_is=29 e_is=+0.2128；Both n_is=125 e_is=−0.1632. XAUUSD H1 Fail n_is=108 e_is=−0.1982；Clear n_is=23 e_is=−0.1365；Both n_is=115 e_is=−0.0592. No cell cleared n_is≥50 and e_is>0. Full 24 stayed closed.
`THICK_EDGE_TVACHWSRHTF_PRESCREEN_FAIL`. Pass 0/6.
Best nonpass proxy ≈0.0501%/day on `XAUUSD-TVACHWSRHTF-H1-TvacHwsrFail-L24-M2-R48-TS48`, n_is=108, e_is=−0.1982, e_oos=+0.1948, proxy 0.0005011377412894879, not admitted. No passer cleared 0.611%/day.
Claimable stays 0.2782. ENABLE=false. near_0p61_claim=false. success_claim_3y_100x=false.
Cloud log `research/evidence/_tvachwsr_prescreen_run.log` left uncommitted. Probe `lib/a6research/scripts/_probe_tvachwsr.py` left uncommitted. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_half_window_size_ratio_htf_2026_12_12/`.
Cloud screen SHA `4865285d1ce907f334d91ee20a0e3d94cd24bc09`. The following commit records this SHA. The cloud screen is not the seal. Hand this tip for the local desk seal on DESKTOP-PKSLKH3.

Runner next family, not opened：`tick-volume-abs-change-half-window-max-ratio-htf`. Half-window max ratio stays unopened. Floor-isolation, order, post-peak-share, #1128, and pop stay held.

## Local screen
Local desk seal on DESKTOP-PKSLKH3. Cloud screen is not the seal.
Identity recheck cleared before the screen. Geometry assert GEOM_OK. Live rolling half-window size ratio matches the frozen later-half mean over earlier-half mean rebuild, maxdiff 0. Sealed late-share, peak-lag, post-peak-share, and isolation rebuilds match those sealed modules, maxdiff 0. Live level differs from sealed late-share, time-centroid, post-peak-share, median-gap, median-time, peak-lag, and isolation. Strategy calls `compute_tvachwsr_z_level(bars, look)`. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782. Floor 1.16. LOOK_H1=24. LOOK_H4=12.

Local H1 resample min_children=4. Seed 1192. EURUSD n=8297, median ≈1.156151, std ≈0.565854, IQR ≈0.408386, near-median ≈0.025913, mean level ≈1.300939. XAUUSD n=8294, median ≈1.127517, std ≈0.504890, IQR ≈0.376835, near-median ≈0.033277, mean level ≈1.244308. Nearly constant did not fire. H4 finite n: EURUSD 2137, XAUUSD 2232. Every finite H1 look on both books has an odd change count, so the later half is one change longer than the earlier half. The even-count ratio had no shared finite bars.

Hold if |Spearman| ≥0.995 or pair inversion ≤0.01 or ≥0.99, or a near-perfect inverse, complement, nearly constant level, or sealed size-form hold. NAMED_HOLDS []. NEIGHBOR_HOLDS []. SEALED_SIZE_HOLDS []. SCREEN_OK True.
- Local H1 versus sealed #1144 late-share Spearman ≈0.819135 / 0.863026, inversion ≈0.167900 / 0.143450. Versus held early-share ≈−0.819135 / −0.863026, inversion ≈0.832100 / 0.856550. Not a near-perfect inverse.
- Versus sealed #1175 time-centroid ≈0.805419 / 0.850322, inversion ≈0.172200 / 0.150200. Versus sealed #1146 median-time ≈0.763428 / 0.815853.
- Versus sealed #1190 post-peak-share ≈−0.284373 / −0.381445, inversion ≈0.594750 / 0.630800. Versus sealed #1142 peak-lag ≈0.501663 / 0.579021.
- Versus sealed #1188 isolation ≈0.224511 / 0.058337. Versus sealed #1186 contrast ≈0.469338 / 0.352540. Versus sealed #1184 margin ≈0.249767 / 0.194532. Versus sealed #1181 switch ≈−0.025875 / −0.130282. Versus sealed #1179 sign ≈0.395735 / 0.390836. Versus sealed #1177 separation ≈0.069317 / 0.009812. Versus held #1178 order ≈0.493867 / 0.522999, inversion ≈0.325661 / 0.314846.
- Versus sealed trough-lag ≈−0.235308 / −0.193623. Versus sealed last-to-mean ≈0.633084 / 0.687777. Versus held pop share ≈−0.073474 / −0.049425. Versus held volume late-share #1082 ≈0.728761 / 0.769643. Closest sealed size form was median-gap ≈0.746903 / 0.724818.

Complements stayed inside the gates. The reported late-share Spearman near 0.82 / 0.86 with inversion near 0.17 / 0.14 stayed inside the standing rescale, inverse, complement, constancy, and size-form rule. The monotonic rescale hold did not fire.

Local prescreen hits **0／6**. EURUSD H1 Fail n_is=119 e_is=−0.1060；Clear n_is=29 e_is=+0.2128；Both n_is=125 e_is=−0.1632. XAUUSD H1 Fail n_is=108 e_is=−0.1982；Clear n_is=23 e_is=−0.1365；Both n_is=115 e_is=−0.0592. No cell cleared n_is≥50 and e_is>0. Full 24 stayed closed.

Status：`THICK_EDGE_TVACHWSRHTF_PRESCREEN_FAIL` **0／6**. Declared 24. Best nonpass proxy ≈**0.0501%/day** on `XAUUSD-TVACHWSRHTF-H1-TvacHwsrFail-L24-M2-R48-TS48`, n_is=108, e_is=−0.1982, e_oos=+0.1948, proxy 0.0005011377412894879, not admitted. Claimable stays 0.2782. ENABLE=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_tvachwsr_seal_run.log`. Local recheck log `research/evidence/_tvachwsr_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_half_window_size_ratio_htf_2026_12_12/`.

Runner next family, not opened：`tick-volume-abs-change-half-window-max-ratio-htf`. Half-window max ratio stays unopened. Floor-isolation, order, #1128, and pop stay held.
Local seal commit 96e5a56f07f2c2a1cec887d915703831eef719fd. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal. Half-window max ratio stays unopened.
