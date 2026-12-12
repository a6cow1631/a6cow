# tick-volume-abs-change-half-window-min-ratio-htf — Track 1 TVACHWMINR

整理時間：2026-12-12 20:57（香港時間 UTC+8）  
Worker：cloud screen · Exness M5  
Branch：`cursor/tick-volume-abs-change-half-window-min-ratio-htf-3a4a`  
Cloud screen：ZERO_FAMILY_EXHAUSTED 0／24 after prescreen 1／6.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not a seal. Local desk seal on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.
Cloud screen SHA `17a32c043deda338cfb27ba85afc9db4dc6d6ab8`. Cloud screen is not the seal.

## Upstream
- #1196 TVACHWMDR：local seal PRESCREEN_FAIL 0／6. Accepted head `7cef5d08689c5c4c3b1467107de44e1db276fade`
- Seal SHA `e2a0d5e8e23f5cc8cd977173a4d67dcf0000559e`
- This tip is built from the #1196 head. Merge-base equals that accepted head.
- Held #1178 is not a base. Floor-isolation and order stay held. Half-window median ratio, half-window max ratio, and half-window size ratio were not reopened.
- The peak-trough family stays closed. Twenty-first-diff and later differences stay closed.
- Pop stays held. #1128 stays held.
- Size-skew, kurtosis, and other higher moments stay closed.
- Run and sign-run features stay closed.
- The accepted #1196 runner still names `tick-volume-abs-change-half-window-min-ratio-htf`. Identity, geometry, and neighbor gates cleared, so this class opened.
- Half-window min ratio is the later-half trough absolute tick-volume change divided by the earlier-half trough. The split uses the sealed late-share midpoint. A non-positive earlier-half trough scores 0. Level is the rolling mean. Floor 1.81, near the EURUSD median ≈1.806. It is not sealed #1196 median-ratio, not sealed #1194 max-ratio, and not sealed #1192 size-ratio. Cloud H1 Spearman versus sealed #1196 ≈0.2234 / 0.2483. Inversion ≈0.4249 / 0.4158. Versus sealed #1194 ≈0.1559 / 0.1030. Inversion ≈0.4482 / 0.4659. Versus sealed #1192 ≈0.2556 / 0.2220. Inversion ≈0.4145 / 0.4252. The monotonic rescale hold did not fire.
- Size-form Spearman versus sealed crackle, snap, jerk, accel, max-share, median-gap, size dispersion, size skew, and last-to-mean stayed below 0.995. Closest sealed size form besides the three sealed half-window ratios was sealed median-gap ≈0.1703 / 0.1407.

## Mechanism
- Live series：sign(window close displacement) × half-window min ratio.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Split the finite look-window absolute changes at `len // 2`, the sealed late-share midpoint. Half-window min ratio is the later-half trough divided by the earlier-half trough.
- Sealed #1192 is the later-half mean divided by the earlier-half mean. Sealed #1194 is the later-half peak divided by the earlier-half peak. Sealed #1196 is the later-half median divided by the earlier-half median. The min ratio is not a rescale of those series on this line.
- Level is the rolling mean of that ratio. Floor 1.81.
- `compute_tvachwminr_z_level` takes that ratio and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD. Geometry assert GEOM_OK. Modes TvacHwminrFail / TvacHwminrClear / TvacHwminrBoth.
- H1 look=24 is finite. H4 look=12 is also finite for this class.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud H1 probe min_children=8.
- EURUSD H1：n=8295, median ≈1.8065, std ≈4.2041, IQR ≈1.9636, near-median share ≈0.007. Not nearly constant. p10 ≈0.7707, p90 ≈5.8333.
- XAUUSD H1：n=8285, median ≈1.9306, std ≈5.6318, IQR ≈2.5648, near-median share ≈0.004. Not nearly constant. p10 ≈0.7944, p90 ≈7.7410.
- Probe versus generated maxdiff 0 on both books at min_children=8. Sealed #1196 median-ratio rebuild maxdiff 0. Sealed #1194 max-ratio rebuild maxdiff 0. Sealed #1192 size-ratio rebuild maxdiff 0. Live level differs from those sealed series, maxdiff ≈44.58 / 45.10 versus median-ratio, ≈44.64 / 45.24 versus max-ratio, and ≈44.58 / 45.28 versus size-ratio. H4 look=12 is finite, EURUSD n=2137, XAUUSD n=2232.

## Neighbor gates
Cloud H1 Spearman, min_children=8. Hold if nearly constant, monotonic rescale Spearman ≥0.995 with pair inversion ≤0.01, |Spearman| ≥0.995, near-perfect inverse, or near complement. The hold did not fire against sealed #1196 median-ratio, sealed #1194 max-ratio, sealed #1192 size-ratio, sealed #1144 late-share, sealed #1175 time-centroid, sealed #1146 median-time, sealed #1142 peak-lag, sealed #1190 post-peak-share, sealed #1188 isolation, sealed #1186 contrast, sealed #1184 margin, sealed #1181 switch, sealed #1179 sign, sealed #1177 separation, or held #1178 order.
- sealed #1196 median-ratio ≈0.2234 / 0.2483, inversion ≈0.4249 / 0.4158
- sealed #1194 max-ratio ≈0.1559 / 0.1030, inversion ≈0.4482 / 0.4659
- sealed #1192 size-ratio ≈0.2556 / 0.2220, inversion ≈0.4145 / 0.4252
- sealed #1144 late-share ≈0.2342 / 0.2120, inversion ≈0.4213 / 0.4288
- held early-share ≈−0.2342 / −0.2120, inversion ≈0.5787 / 0.5712. Not a near-perfect inverse.
- sealed #1175 time-centroid ≈0.2314 / 0.2031, inversion ≈0.4222 / 0.4316
- sealed #1146 median-time ≈0.2076 / 0.1826, inversion ≈0.4299 / 0.4380
- sealed #1142 peak-lag ≈0.1029 / 0.1237, inversion ≈0.4654 / 0.4589
- sealed #1190 post-peak-share ≈−0.0373 / −0.1005, inversion ≈0.5124 / 0.5333
- sealed #1143 trough-lag ≈−0.4468 / −0.4649
- sealed last-to-mean ≈0.1925 / 0.1439
- sealed #1188 isolation ≈0.0361 / −0.0456
- sealed #1186 contrast ≈0.0269 / 0.0057
- sealed #1184 margin ≈0.3347 / 0.4411
- sealed #1181 switch ≈−0.0402 / −0.0692
- sealed #1179 sign ≈0.3370 / 0.3101
- sealed #1177 separation ≈0.0551 / 0.0276
- held #1178 order ≈0.3794 / 0.3992
- held pop share ≈−0.0576 / −0.0070
- held volume late-share #1082 ≈0.1962 / 0.1542
- sealed max-share ≈0.0724 / 0.0214
- sealed median-gap ≈0.1703 / 0.1407
- sealed size dispersion ≈0.0803 / 0.0543
- sealed size skew ≈0.0522 / 0.0085
- sealed crackle size ≈0.0068 / −0.0542
- sealed snap size ≈0.0099 / −0.0605
- sealed jerk size ≈0.0049 / −0.0590
- sealed accel size ≈−0.0060 / −0.0593

SHARE_HOLD false. NAMED_HOLD false. SEALED_SIZE_HOLD false. ABS_IDENTITY_HOLD false. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.

## Cloud screen
Cloud screen is not the seal. Source `local_npz_cache_force_fetch_false`.
Cloud prescreen hits 1/6. EURUSD H1 Fail n_is=97 e_is=−0.2274；Clear n_is=45 e_is=−0.4058；Both n_is=108 e_is=−0.2411. XAUUSD H1 Fail n_is=101 e_is=−0.0812；Clear n_is=36 e_is=+0.2173；Both n_is=109 e_is=+0.0404. The standing hit rule fired on `XAUUSD-TVACHWMINRHTF-H1-TvacHwminrBoth-L24-M2-R48-TS48` because n_is≥50 and e_is>0, so the full 24 opened.
`THICK_EDGE_TVACHWMINRHTF_ZERO_FAMILY_EXHAUSTED`. Pass 0/24.
Best nonpass proxy ≈0.0057%/day on `GBPUSD-TVACHWMINRHTF-H1-TvacHwminrFail-L24-M2-R48-TS48`, n_is=98, e_is=−0.1432, e_oos=+0.0184, proxy 0.00005731576229346474, not admitted. No passer cleared 0.611%/day.
Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.
Cloud log `research/evidence/_tvachwminr_prescreen_run.log` left uncommitted. Probe `lib/a6research/scripts/_probe_tvachwminr.py` left uncommitted. Probe log `research/evidence/_tvachwminr_probe_run.log` left uncommitted. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_half_window_min_ratio_htf_2026_12_12/`.
The cloud screen is not the seal. Hand this tip for the local desk seal on DESKTOP-PKSLKH3.

Runner next family, not opened：`tick-volume-abs-change-half-window-iqr-ratio-htf`. Half-window IQR ratio was identity-gated only as the following mechanism and stays unopened. Versus this min-ratio series Spearman ≈0.0839 / 0.0755. Floor-isolation, order, half-window median ratio, half-window max ratio, half-window size ratio, #1128, and pop stay held.
Do not merge #1196, #1194, #1192, or any earlier PR.
