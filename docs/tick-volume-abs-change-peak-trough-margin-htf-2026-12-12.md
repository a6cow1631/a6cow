# tick-volume-abs-change-peak-trough-margin-htf — Track 1 TVACPTM

整理時間：2026-12-12 19:50（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-peak-trough-margin-htf-3a4a`  
Local seal：PRESCREEN_FAIL 0／6. Full 24 stayed closed.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## Upstream
- #1181 TVACPTSW：local seal PRESCREEN_FAIL 0／6. Full 24 stayed closed. Accepted head `83cc02868600277a28e5f63d909500bbd6eaf895`
- Seal SHA `98f678c75fd6a1e8a8dad46a7609432ed9c59267`
- This tip is built from the #1181 head. Held #1178 head `637472d6edff05971a3c9c7733c73e1801aadef3` is not an ancestor. Order-family files are not on this tip.
- #1128 is not an ancestor. #1181 seal `98f678c75fd6a1e8a8dad46a7609432ed9c59267` is an ancestor. #1179 seal `562176ee5c50dd7f98baeb5467059e2b735ab1d7` is an ancestor.
- Peak-trough switch stays sealed. Peak-trough sign stays sealed. Peak-trough separation stays sealed. Peak-trough order stays held and was not reopened. Early-share stays held. Twenty-first-diff and later differences stay closed. Look and tot stay locked.
- Pop stays held. #1128 stays held.
- Size-skew, kurtosis, and other higher moments stay closed.
- Run and sign-run features stay closed.
- The accepted #1181 runner names `tick-volume-abs-change-peak-trough-margin-htf`. That name is the class screened here. The runner names the class and does not define the series. Peak-trough margin is `(peak − trough) / (peak + trough)`, where peak is the largest look-window absolute tick-volume change and trough is the smallest. When both extrema are zero the margin is 0. Level is the rolling mean. Floor 0.96, near the EURUSD median ≈0.976. It is not sealed switch, not sealed sign, not separation, and not held order.
- The written size-form hold is versus a sealed size form. Margin Spearman versus sealed crackle, snap, jerk, accel, max-share, median-gap, size dispersion, and last-to-mean stayed below 0.995. SIZE_FORM_SEALED_HITS empty.

## Mechanism
- Live series：sign(window close displacement) × `(peak − trough) / (peak + trough)`.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Peak is the largest absolute change in the look window. Trough is the smallest.
- Sealed #1181 is the rolling mean of the sign switch. Margin versus sealed switch Spearman ≈−0.1479 / −0.2063 at min_children=8. Not a monotonic rescale.
- Sealed #1179 is the rolling mean of the sign. Margin versus sealed sign Spearman ≈0.0774 / 0.0698.
- Sealed #1177 is the absolute time gap. Margin versus sealed separation Spearman ≈0.0543 / 0.0114.
- Held #1178 is the signed time gap. Margin versus held order Spearman ≈0.0445 / 0.0836.
- Level is the rolling mean of that margin. Floor 0.96.
- `compute_tvacptm_z_level` takes that margin and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD. Geometry assert GEOM_OK. Modes TvacptmFail / TvacptmClear / TvacptmBoth.
- H1 look=24 is finite. H4 look=12 is also finite for this class.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud H1 probe min_children=8. Local seal, if accepted, reruns min_children=4.
- EURUSD H1：n=8295, median ≈0.9759, std ≈0.0227, IQR ≈0.0274, near-median share ≈0.409. Not nearly constant. p10 ≈0.9374, p90 ≈0.9918.
- XAUUSD H1：n=8285, median ≈0.9789, std ≈0.0202, IQR ≈0.0241, near-median share ≈0.453. Not nearly constant. p10 ≈0.9434, p90 ≈0.9941.
- Probe versus generated maxdiff 0 on both books at min_children=4. Local finite n: EURUSD 8297, XAUUSD 8294. H4 look=12 is finite, EURUSD n=2137, XAUUSD n=2232.
- Raw margin mean ≈0.9695 on EURUSD and ≈0.9737 on XAUUSD.

## Neighbor gates
Cloud H1 Spearman, min_children=8. Hold if nearly constant, monotonic rescale Spearman ≥0.995 with pair inversion ≤0.01, |Spearman| ≥0.995, near-perfect inverse, or near complement. The hold did not fire against sealed #1181 switch, sealed #1179 sign, sealed #1177 separation, or held #1178 order.
- sealed #1181 switch ≈−0.1479 / −0.2063, inversion ≈0.5789 / 0.6050
- sealed #1179 sign ≈0.0774 / 0.0698, inversion ≈0.4730 / 0.4764
- sealed #1177 separation ≈0.0543 / 0.0114, inversion ≈0.4817 / 0.4962
- held #1178 order ≈0.0445 / 0.0836, inversion ≈0.4858 / 0.4720
- sealed peak-lag minus trough-lag ≈0.0446 / 0.0835
- sealed #1142 peak-lag ≈−0.0101 / 0.0673
- sealed #1143 trough-lag ≈−0.0422 / −0.0685
- sealed #1175 time-centroid ≈0.0657 / 0.0662
- sealed #1144 late-share ≈0.0666 / 0.0725
- sealed #1146 median-time ≈0.0503 / 0.0701
- sealed #1141 last-to-mean ≈0.0384 / 0.0467
- held early-share ≈−0.0666 / −0.0725
- held pop share ≈−0.0444 / 0.0019
- held #1082 volume late share ≈0.1012 / 0.0561
- volume-time centroid ≈0.1002 / 0.0527
- sealed max-share ≈0.4789 / 0.4087
- sealed median-gap ≈0.2441 / 0.2348
- sealed size dispersion ≈0.5297 / 0.5087
- sealed crackle size ≈0.3013 / 0.1296
- sealed snap size ≈0.3120 / 0.1433
- sealed jerk size ≈0.3290 / 0.1615
- sealed accel size ≈0.3505 / 0.2056

SHARE_HOLD false. NAMED_HOLD false. SEALED_SIZE_HOLD false. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.

## Cloud screen
Cloud screen is not the seal. Source `local_npz_cache_force_fetch_false`.
Cloud prescreen hits 0/6. EURUSD H1 Fail n_is=164 e_is=−0.1587；Clear n_is=48 e_is=−0.2172；Both n_is=171 e_is=−0.2299. XAUUSD H1 Fail n_is=151 e_is=−0.0536；Clear n_is=39 e_is=−0.2407；Both n_is=164 e_is=−0.0968. No cell cleared n_is≥50 and e_is>0, so the full 24 stayed closed.
`THICK_EDGE_TVACPTMHTF_PRESCREEN_FAIL`.
Best nonpass proxy ≈0.0551%/day on `XAUUSD-TVACPTMHTF-H1-TvacptmClear-L24-M2-R48-TS48`, n_is=39, e_is=−0.2407, e_oos=+0.3252, proxy 0.0005514331213804734, not admitted. No passer cleared 0.611%/day.
Claimable stays 0.2782. ENABLE=false. near_0p61_claim=false. success_claim_3y_100x=false.
Cloud log `research/evidence/_tvacptm_prescreen_run.log` left uncommitted. Probe `lib/a6research/scripts/_probe_tvacptm.py` and probe log left uncommitted. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_peak_trough_margin_htf_2026_12_12/`.
Runner next family, not opened: `tick-volume-abs-change-peak-trough-contrast-htf`.
Cloud screen SHA `10d84b3ff4c6b349e5e41bb39c927ef30add0e88`. The screen commit is not moved. This commit records that SHA.
Do not merge. Peak-trough order stays held. Peak-trough switch stays sealed. Early-share stays held. #1128 and pop stay held. No second tip.

## Local screen
Cloud PRESCREEN_FAIL is not this seal. Local gate figures match the cloud screen. Cloud is still not the seal.
Source `local_npz_cache_force_fetch_false`. Bar hashes `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12` and `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`.
Identity cleared before the screen. Local H1 min_children=4. Live rolling margin level matches the rebuilt margin series, maxdiff 0. EURUSD n=8297 median ≈0.9759 std ≈0.0227. XAUUSD n=8294 median ≈0.9789 std ≈0.0203. Versus sealed #1181 switch Spearman ≈−0.1675 / −0.2247, inversion ≈0.5752 / 0.6084. Versus sealed #1179 sign ≈0.0741 / 0.0687, inversion ≈0.4749 / 0.4793. Versus sealed #1177 separation ≈0.0540 / 0.0086, inversion ≈0.4792 / 0.4938. Versus held #1178 order ≈0.0433 / 0.0827, inversion ≈0.4884 / 0.4703. The monotonic rescale hold did not fire. Not nearly constant.
Local prescreen hits 0/6. EURUSD H1 Fail n_is=164 e_is=−0.1587；Clear n_is=48 e_is=−0.2172；Both n_is=171 e_is=−0.2299. XAUUSD H1 Fail n_is=151 e_is=−0.0536；Clear n_is=39 e_is=−0.2407；Both n_is=164 e_is=−0.0968. No cell cleared n_is≥50 and e_is>0, so the full 24 stayed closed.
`THICK_EDGE_TVACPTMHTF_PRESCREEN_FAIL`.
Best nonpass proxy ≈0.0551%/day on `XAUUSD-TVACPTMHTF-H1-TvacptmClear-L24-M2-R48-TS48`, n_is=39, e_is=−0.2407, e_oos=+0.3252, proxy 0.0005514331213804734, not admitted. No passer cleared 0.611%/day.
Claimable stays 0.2782. ENABLE=false. near_0p61_claim=false. success_claim_3y_100x=false.
Local log `research/evidence/_tvacptm_seal_run.log`. Local recheck log `research/evidence/_tvacptm_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_peak_trough_margin_htf_2026_12_12/`.
Runner next family, not opened: `tick-volume-abs-change-peak-trough-contrast-htf`.
Cloud screen SHA `10d84b3ff4c6b349e5e41bb39c927ef30add0e88`. Local seal commit `22ac2fb62edd35be1fa19e55854cb7b1f47860a7`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Peak-trough order stays held. Peak-trough switch stays sealed. Peak-trough sign stays sealed. Peak-trough separation stays sealed. Early-share stays held. #1128 and pop stay held. Peak-trough-contrast stays unopened. No second tip.
