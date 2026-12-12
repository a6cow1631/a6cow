# tick-volume-abs-change-lag5-memory-htf — Track 1 TVACL5

整理時間：2026-12-12 21:55（香港時間 UTC+8）  
Worker：cloud screen · Exness M5 cache  
Branch：`cursor/tick-volume-abs-change-lag5-memory-htf-3a4a`  
Cloud screen：PRESCREEN_FAIL 0／6. Full 24 not opened.  
Cloud screen is not the seal. The local desk seal is the seal.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Geometry is not a daily rate.

## Upstream
- #1204 TVACHWSTDR：local seal PRESCREEN_FAIL 0／6. Accepted head `2dcbac22cba0be7b09904b84d3b421e70ba852a6`
- Seal SHA `c018475a824d0e6b9e41ddec1dc52f0052c01120`
- This tip is built from the #1204 head. Merge-base equals that accepted head.
- Held #1178 is not a base. Floor-isolation and order stay held. Half-window std ratio, MAD ratio, IQR ratio, min ratio, median ratio, max ratio, and size ratio were not reopened. Half-window range ratio stays held as a near-duplicate of sealed max ratio and was not reopened.
- The half-window ratio layer is closed. The peak-trough family stays closed. Twenty-first-diff and later differences stay closed.
- Pop stays held. #1128 stays held.
- Size-skew, kurtosis, and other higher moments stay closed.
- Run and sign-run features stay closed.
- The accepted #1204 runner names no family after held range-ratio. Lag-5 memory is the next unused abs-change memory order after sealed lag-4. Identity, geometry, and neighbor gates cleared, so this class opened.
- Lag-5 memory is the Pearson of look-window `|Δtv[j]|` with `|Δtv[j-5]|`, mapped to `(corr+1)/2`. Level is the rolling mean. Floor 0.46, near the EURUSD median ≈0.4601. It is not sealed #1140 lag-4, not sealed #1137 lag-3, not sealed #1136 lag-2, and not sealed change-size lag-1 memory. Cloud H1 Spearman versus sealed #1140 ≈0.2090 / 0.1459. Inversion ≈0.4295 / 0.4513. Versus sealed #1137 ≈−0.1981 / 0.1090. Inversion ≈0.5657 / 0.4629. Versus sealed #1136 ≈−0.1034 / −0.0383. Inversion ≈0.5350 / 0.5134. Versus sealed change-size memory ≈−0.0878 / −0.2494. Inversion ≈0.5295 / 0.5846. Versus sealed #1204 std-ratio ≈−0.0410 / 0.1216. Inversion ≈0.5146 / 0.4598. Versus sealed #1194 max-ratio ≈−0.0284 / 0.1056. Inversion ≈0.5106 / 0.4654. The monotonic rescale hold did not fire. |Spearman| stayed below 0.995. Pair inversion stayed above 0.01.
- Size-form Spearman versus sealed crackle, snap, jerk, accel, max-share, median-gap, size dispersion, size skew, last-to-mean, the sealed half-window ratios, and the sealed lag memories stayed below 0.995. Closest sealed size form was sealed change-size memory ≈−0.0878 / −0.2494.

## Mechanism
- Live series：sign(window close displacement) × lag-5 Pearson of look-window absolute tick-volume changes, mapped to `(corr+1)/2`.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Memory is the Pearson of `|Δtv[j]|` with `|Δtv[j−5]|`. Drop non-finite pairs. Require at least 7 changes and 4 finite pairs. Skip if either side std ≤1e-12.
- Sealed #1140 is lag-4. Sealed #1137 is lag-3. Sealed #1136 is lag-2. Sealed change-size memory is lag-1. Held lag-1 memory is that same sealed lag-1 series. The lag-5 series is not a rescale of those series on this line.
- Level is the rolling mean of that lag-5 memory. Floor 0.46.
- `compute_tvacl5_z_level` correlates `arr[:-5]` with `arr[5:]` and maps the correlation to (corr+1)/2, then signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD, at min_children=8 and at screen min_children=4. Geometry assert GEOM_OK. Modes Tvacl5Fail / Tvacl5Clear / Tvacl5Both.
- H1 look=24 is finite. H4 look=12 is also finite for this class.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud H1 probe min_children=8.
- EURUSD H1：n=8295, median ≈0.4601, std ≈0.0687, IQR ≈0.0919, near-median share ≈0.103. Not nearly constant. p10 ≈0.3809, p90 ≈0.5543.
- XAUUSD H1：n=8285, median ≈0.4286, std ≈0.0804, IQR ≈0.1063, near-median share ≈0.105. Not nearly constant. p10 ≈0.3390, p90 ≈0.5392.
- Probe versus generated maxdiff 0 on both books at min_children=8 and at screen min_children=4. Sealed #1140 lag-4 rebuild maxdiff 0. Live level differs from sealed lag-4, maxdiff ≈0.336 / 0.398. Live level also differs from sealed lag-3, lag-2, change-size memory, sealed #1204 std-ratio, and sealed #1194 max-ratio. H4 look=12 is finite, EURUSD n=2137, XAUUSD n=2232.

## Neighbor gates
Cloud H1 Spearman, min_children=8. Hold if nearly constant, monotonic rescale Spearman ≥0.995 with pair inversion ≤0.01, |Spearman| ≥0.995, near-perfect inverse, or near complement. The hold did not fire against sealed #1140 lag-4, sealed #1137 lag-3, sealed #1136 lag-2, sealed change-size memory, sealed #1204 std-ratio, sealed #1202 MAD-ratio, sealed #1200 IQR-ratio, sealed #1198 min-ratio, sealed #1196 median-ratio, sealed #1194 max-ratio, sealed #1192 size-ratio, sealed #1144 late-share, sealed #1175 time-centroid, sealed #1190 post-peak-share, sealed isolation, contrast, margin, switch, sign, separation, held #1178 order, or held pop.
- sealed #1140 lag-4 ≈0.2090 / 0.1459, inversion ≈0.4295 / 0.4513
- sealed #1137 lag-3 ≈−0.1981 / 0.1090, inversion ≈0.5657 / 0.4629
- sealed #1136 lag-2 ≈−0.1034 / −0.0383, inversion ≈0.5350 / 0.5134
- sealed change-size memory ≈−0.0878 / −0.2494, inversion ≈0.5295 / 0.5846
- sealed #1204 std-ratio ≈−0.0410 / 0.1216, inversion ≈0.5146 / 0.4598
- sealed #1202 MAD-ratio ≈0.0127 / 0.1367, inversion ≈0.4957 / 0.4538
- sealed #1200 IQR-ratio ≈−0.0707 / 0.1649, inversion ≈0.5243 / 0.4451
- sealed #1194 max-ratio ≈−0.0284 / 0.1056, inversion ≈0.5106 / 0.4654
- sealed #1144 late-share ≈−0.0657 / 0.0384, inversion ≈0.5218 / 0.4874
- sealed #1175 time-centroid ≈−0.0647 / 0.0411, inversion ≈0.5214 / 0.4867
- held #1178 order ≈−0.0547 / −0.0034, inversion ≈0.5181 / 0.5012
- held pop share ≈0.0254 / 0.0314, inversion ≈0.4911 / 0.4895
- sealed accel size ≈−0.0538 / 0.2376

SHARE_HOLD false. NAMED_HOLD false. SEALED_SIZE_HOLD false. ABS_IDENTITY_HOLD false. LAG5_MEMORY_HOLD false. SURVIVOR. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series. The closest named neighbor by absolute Spearman is sealed change-size memory at ≈−0.0878 / −0.2494. That stays below the 0.995 hold gate, and the pair inversion stays above 0.01.

Screen resample min_children=4 reprint, not the identity gate: versus sealed #1140 ≈0.2096 / 0.1397. Versus sealed #1137 ≈−0.1961 / 0.1159. Versus sealed #1136 ≈−0.1028 / −0.0339. Versus change-size memory ≈−0.0876 / −0.2533. Versus sealed #1204 ≈−0.0420 / 0.1146. Versus sealed #1194 ≈−0.0293 / 0.0997. Holds still did not fire. EURUSD screen median ≈0.4601. XAUUSD screen median ≈0.4283.

## Cloud screen
Cloud screen is not the seal. Source `local_npz_cache_force_fetch_false`.
Cloud prescreen hits 0/6. EURUSD H1 Fail n_is=126 e_is=−0.0782；Clear n_is=36 e_is=−0.5521；Both n_is=130 e_is=−0.1453. XAUUSD H1 Fail n_is=89 e_is=−0.0931；Clear n_is=18 e_is=+0.2440；Both n_is=92 e_is=−0.0798. No cell has n_is≥50 and e_is>0, so the full 24 stayed closed.
`THICK_EDGE_TVACL5HTF_PRESCREEN_FAIL`. Pass 0/6. Declared 24 stayed closed.
Best nonpass proxy ≈0.0970%/day on `XAUUSD-TVACL5HTF-H1-Tvacl5Both-L24-M2-R48-TS48`, n_is=92, e_is=−0.0798, e_oos=+0.5351, proxy 0.0009698444668006144, not admitted. No passer cleared 0.611%/day.
Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.
Cloud log `research/evidence/_tvacl5_screen_run.log` left uncommitted. Probe `lib/a6research/scripts/_probe_tvacl5.py` left uncommitted. Probe log `research/evidence/_tvacl5_probe_run.log` left uncommitted. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_lag5_memory_htf_2026_12_12/`.
Cloud screen SHA `4c7eabfe87b13cef8f778e58d071df77da0ebbb7`. The cloud screen is not the seal. The local desk seal is the seal.

Runner next family, not opened：`tick-volume-abs-change-lag6-memory-htf`. Lag-6 memory stays unopened. Do not open a class after lag-5. Half-window range ratio stays held. Floor-isolation, order, #1128, and pop stay held.
Do not merge #1204, #1203, #1202, or any earlier PR.
