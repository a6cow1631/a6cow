# tick-volume-abs-change-half-window-max-ratio-htf — Track 1 TVACHWMR

整理時間：2026-12-12 20:42（香港時間 UTC+8）  
Worker：local desk seal DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-half-window-max-ratio-htf-3a4a`  
Local screen：PRESCREEN_FAIL 0／6. Full 24 stayed closed.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not a seal. The local desk ran the screen and the seal. Geometry is not a daily rate.

## Upstream
- #1192 TVACHWSR：local seal PRESCREEN_FAIL 0／6. Accepted head `b5ec77f781699e4320cc5a0e1f59466fc0bdc78b`
- Seal SHA `96e5a56f07f2c2a1cec887d915703831eef719fd`
- This tip is built from the #1192 head. Merge-base equals that accepted head.
- Held #1178 is not a base. Floor-isolation and order stay held. Half-window size ratio was not reopened.
- The peak-trough family stays closed. Twenty-first-diff and later differences stay closed.
- Pop stays held. #1128 stays held.
- Size-skew, kurtosis, and other higher moments stay closed.
- Run and sign-run features stay closed.
- The accepted #1192 runner still names `tick-volume-abs-change-half-window-max-ratio-htf`. Identity, geometry, and neighbor gates cleared, so this class opened.
- Half-window max ratio is the later-half peak absolute tick-volume change divided by the earlier-half peak. The split uses the sealed late-share midpoint. A non-positive earlier-half peak scores 0. Level is the rolling mean. Floor 1.25, near the EURUSD median ≈1.248. It is not sealed #1192 size-ratio. Cloud H1 Spearman versus sealed #1192 ≈0.8831 / 0.8729. Inversion ≈0.1436 / 0.1536. The monotonic rescale hold did not fire.
- Size-form Spearman versus sealed crackle, snap, jerk, accel, max-share, median-gap, size dispersion, size skew, and last-to-mean stayed below 0.995. Closest size form was sealed median-gap ≈0.6874 / 0.6682.

## Mechanism
- Live series：sign(window close displacement) × half-window max ratio.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Split the finite look-window absolute changes at `len // 2`, the sealed late-share midpoint. Half-window max ratio is the later-half peak divided by the earlier-half peak.
- Sealed #1192 is the later-half mean divided by the earlier-half mean. The peak ratio is not a rescale of that mean ratio on this line.
- Level is the rolling mean of that ratio. Floor 1.25.
- `compute_tvachwmr_z_level` takes that ratio and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD. Geometry assert GEOM_OK. Modes TvacHwmrFail / TvacHwmrClear / TvacHwmrBoth.
- H1 look=24 is finite. H4 look=12 is also finite for this class.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud H1 probe min_children=8. Those cloud figures are not the desk seal.
- EURUSD H1：n=8295, median ≈1.2485, std ≈1.2452, IQR ≈0.7090, near-median share ≈0.019. Not nearly constant. p10 ≈0.8573, p90 ≈2.8913.
- XAUUSD H1：n=8285, median ≈1.2326, std ≈1.0347, IQR ≈0.5739, near-median share ≈0.023. Not nearly constant. p10 ≈0.8378, p90 ≈2.1833.
- Probe versus generated maxdiff 0 on both books at min_children=8. Sealed #1192 size-ratio rebuild maxdiff 0. H4 look=12 is finite, EURUSD n=2137, XAUUSD n=2232.

## Neighbor gates
Cloud H1 Spearman, min_children=8. Hold if nearly constant, monotonic rescale Spearman ≥0.995 with pair inversion ≤0.01, |Spearman| ≥0.995, near-perfect inverse, or near complement. The hold did not fire against sealed #1192 size-ratio, sealed #1144 late-share, sealed #1175 time-centroid, sealed #1146 median-time, sealed #1142 peak-lag, sealed #1190 post-peak-share, sealed #1188 isolation, sealed #1186 contrast, sealed #1184 margin, sealed #1181 switch, sealed #1179 sign, sealed #1177 separation, or held #1178 order.
- sealed #1192 size-ratio ≈0.8831 / 0.8729, inversion ≈0.1436 / 0.1536
- sealed #1144 late-share ≈0.6715 / 0.7199, inversion ≈0.2509 / 0.2310
- held early-share ≈−0.6715 / −0.7199, inversion ≈0.7491 / 0.7690. Not a near-perfect inverse.
- sealed #1175 time-centroid ≈0.6652 / 0.7122, inversion ≈0.2520 / 0.2336
- sealed #1146 median-time ≈0.6433 / 0.7063, inversion ≈0.2600 / 0.2340
- sealed #1142 peak-lag ≈0.5246 / 0.5891, inversion ≈0.3159 / 0.2904
- sealed #1190 post-peak-share ≈−0.3625 / −0.4345, inversion ≈0.6226 / 0.6490
- sealed #1143 trough-lag ≈−0.1568 / −0.1128
- sealed last-to-mean ≈0.5292 / 0.5987
- sealed #1188 isolation ≈0.3752 / 0.2451
- sealed #1186 contrast ≈0.5512 / 0.4476
- sealed #1184 margin ≈0.2732 / 0.2017
- sealed #1181 switch ≈−0.0038 / −0.1120
- sealed #1179 sign ≈0.3735 / 0.3587
- sealed #1177 separation ≈−0.0053 / 0.0024
- held #1178 order ≈0.4581 / 0.4814
- held pop share ≈−0.1049 / −0.0707
- held volume late-share #1082 ≈0.6155 / 0.6522
- sealed max-share ≈0.5919 / 0.4856
- sealed median-gap ≈0.6874 / 0.6682
- sealed size dispersion ≈0.5687 / 0.4654
- sealed size skew ≈0.5906 / 0.4832
- sealed crackle size ≈0.1315 / 0.0771
- sealed snap size ≈0.1276 / 0.0761
- sealed jerk size ≈0.1400 / 0.0878
- sealed accel size ≈0.1301 / 0.1048

SHARE_HOLD false. NAMED_HOLD false. SEALED_SIZE_HOLD false. ABS_IDENTITY_HOLD false. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.

## Cloud screen
Cloud screen is not the seal. Source `local_npz_cache_force_fetch_false`.
Cloud prescreen hits 0/6. EURUSD H1 Fail n_is=121 e_is=−0.1755；Clear n_is=34 e_is=+0.1293；Both n_is=129 e_is=−0.2204. XAUUSD H1 Fail n_is=108 e_is=−0.1446；Clear n_is=28 e_is=−0.0333；Both n_is=115 e_is=−0.1311. No cell cleared n_is≥50 and e_is>0. Full 24 stayed closed.
`THICK_EDGE_TVACHWMRHTF_PRESCREEN_FAIL`. Pass 0/6.  
Cloud screen SHA `ac7ce26a4db99a81f82b66cb6280a15db0d9e057`. This SHA is the screen commit, not the seal.
Best nonpass proxy ≈0.0633%/day on `XAUUSD-TVACHWMRHTF-H1-TvacHwmrFail-L24-M2-R48-TS48`, n_is=108, e_is=−0.1446, e_oos=+0.2257, proxy 0.0006333959810013154, not admitted. No passer cleared 0.611%/day.
Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.
Cloud log `research/evidence/_tvachwmr_prescreen_run.log` left uncommitted. Probe `lib/a6research/scripts/_probe_tvachwmr.py` left uncommitted. Probe log `research/evidence/_tvachwmr_probe_run.log` left uncommitted. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_half_window_max_ratio_htf_2026_12_12/`.
The cloud screen is not the seal. The local desk seal is the seal.

## Local screen
Local desk seal on DESKTOP-PKSLKH3. Cloud screen is not the seal.
Identity recheck cleared before the screen. Geometry assert GEOM_OK. Live rolling half-window max ratio matches the frozen later-half peak over earlier-half peak rebuild, maxdiff 0. Sealed #1192 size-ratio, late-share, peak-lag, post-peak-share, and isolation rebuilds match those sealed modules, maxdiff 0. Live level differs from sealed #1192 size-ratio, late-share, time-centroid, post-peak-share, median-gap, median-time, peak-lag, and isolation. Strategy calls `compute_tvachwmr_z_level(bars, look)`. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782. Floor 1.25. LOOK_H1=24. LOOK_H4=12.

Local screen H1 resample min_children=4. Seed 1194. EURUSD n=8297, median ≈1.247980, std ≈1.253349, IQR ≈0.709686, near-median ≈0.019284, mean level ≈1.648610. XAUUSD n=8294, median ≈1.233517, std ≈1.034887, IQR ≈0.574307, near-median ≈0.023511, mean level ≈1.488564. Nearly constant did not fire. H4 finite n: EURUSD 2137, XAUUSD 2232. Cloud identity figures used min_children=8 and are not the desk seal. Local min_children=8 reprint matched the cloud identity figures within the same books.

Hold if |Spearman| ≥0.995 or pair inversion ≤0.01 or ≥0.99, or a near-perfect inverse, complement, nearly constant level, or sealed size-form hold. NAMED_HOLDS []. NEIGHBOR_HOLDS []. SEALED_SIZE_HOLDS []. SCREEN_OK True.
- Local H1 versus sealed #1192 size-ratio Spearman ≈0.883063 / 0.873888, inversion ≈0.146650 / 0.152550.
- Versus sealed #1144 late-share ≈0.671643 / 0.721160, inversion ≈0.255500 / 0.226950. Versus held early-share ≈−0.671643 / −0.721160, inversion ≈0.744500 / 0.773050. Not a near-perfect inverse.
- Versus sealed #1175 time-centroid ≈0.665248 / 0.713348, inversion ≈0.256200 / 0.230550. Versus sealed #1146 median-time ≈0.643677 / 0.707001.
- Versus sealed #1190 post-peak-share ≈−0.361876 / −0.434344, inversion ≈0.621650 / 0.655600. Versus sealed #1142 peak-lag ≈0.524512 / 0.589574.
- Versus sealed #1188 isolation ≈0.374370 / 0.245289. Versus sealed #1186 contrast ≈0.550826 / 0.446674. Versus sealed #1184 margin ≈0.272541 / 0.199493. Versus sealed #1181 switch ≈−0.001674 / −0.117238. Versus sealed #1179 sign ≈0.373695 / 0.361428. Versus sealed #1177 separation ≈−0.005596 / 0.001503. Versus held #1178 order ≈0.457811 / 0.482754, inversion ≈0.340957 / 0.331148.
- Versus sealed trough-lag ≈−0.156549 / −0.114570. Versus sealed last-to-mean ≈0.529593 / 0.599033. Versus held pop share ≈−0.105897 / −0.073230. Versus held volume late-share #1082 ≈0.616113 / 0.652593. Closest sealed size form was median-gap ≈0.687276 / 0.667506, inversion ≈0.243800 / 0.256550.
- Unopened half-window median ratio was recorded only: Spearman ≈0.521216 / 0.524090, inversion ≈0.324300 / 0.313250. It was not a hold and was not opened.

Complements stayed inside the gates. The reported #1192 Spearman near 0.88 / 0.87 with inversion near 0.15 stayed inside the standing rescale, inverse, complement, constancy, and size-form rule. The monotonic rescale hold did not fire.

Local prescreen hits **0／6**. EURUSD H1 Fail n_is=121 e_is=−0.1755；Clear n_is=34 e_is=+0.1293；Both n_is=129 e_is=−0.2204. XAUUSD H1 Fail n_is=108 e_is=−0.1446；Clear n_is=28 e_is=−0.0333；Both n_is=115 e_is=−0.1311. No cell cleared n_is≥50 and e_is>0. Full 24 stayed closed. The hard screen rejected the Clear cell for n_is=34 and for IS≪OOS. That hard-screen rejection is separate from the standing hit rule.

Status：`THICK_EDGE_TVACHWMRHTF_PRESCREEN_FAIL` **0／6**. Declared 24. Best nonpass proxy ≈**0.0633%/day** on `XAUUSD-TVACHWMRHTF-H1-TvacHwmrFail-L24-M2-R48-TS48`, n_is=108, e_is=−0.1446, e_oos=+0.2257, proxy 0.0006333959810013154, not admitted. The hard screen rejected that cell for e_is≤0 and IS≪OOS is_ratio=−0.641<0.6. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_tvachwmr_seal_run.log`. Local recheck log `research/evidence/_tvachwmr_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_half_window_max_ratio_htf_2026_12_12/`. Local screen finished 2026-12-12 20:41 HKT.

Runner next family, not opened：`tick-volume-abs-change-half-window-median-ratio-htf`. Half-window median ratio stays unopened. Floor-isolation, order, half-window size ratio, #1128, and pop stay held.
Local seal commit 0b5d4c140d73c9e2b7ede9de0a35ccb2cb426cb5. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal. Half-window median ratio stays unopened.
Do not merge #1192 or any earlier PR.
