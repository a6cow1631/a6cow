# tick-volume-abs-change-half-window-size-ratio-htf — Track 1 TVACHWSR

整理時間：2026-12-12 20:26（香港時間 UTC+8）  
Worker：cloud screen · Exness M5  
Branch：`cursor/tick-volume-abs-change-half-window-size-ratio-htf-3a4a`  
Cloud screen：PRESCREEN_FAIL 0／6. Full 24 stayed closed.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not a seal. Local desk seal on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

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
Do not merge #1190 or any earlier PR.
