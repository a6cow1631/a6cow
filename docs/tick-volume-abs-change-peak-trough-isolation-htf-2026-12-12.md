# tick-volume-abs-change-peak-trough-isolation-htf — Track 1 TVACPTI

整理時間：2026-12-12 20:10（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-peak-trough-isolation-htf-3a4a`  
Local seal：PRESCREEN_FAIL 0／6. Full 24 stayed closed.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## Upstream
- #1186 TVACPTC：local seal PRESCREEN_FAIL 0／6. Full 24 stayed closed. Accepted head `4d9174b8a8e276dcc78f86eb29c548da3cd3d1ec`
- Seal SHA `7fc5bdae47847f254f038b646577dfb59bb3363d`
- This tip is built from the #1186 head. Held #1178 head `637472d6edff05971a3c9c7733c73e1801aadef3` is not an ancestor. Order-family files are not on this tip.
- #1128 is not an ancestor. #1186 seal `7fc5bdae47847f254f038b646577dfb59bb3363d` is an ancestor. #1184 seal `22ac2fb62edd35be1fa19e55854cb7b1f47860a7` is an ancestor.
- Peak-trough contrast stays sealed. Peak-trough margin stays sealed. Peak-trough switch stays sealed. Peak-trough sign stays sealed. Peak-trough separation stays sealed. Peak-trough order stays held and was not reopened. Early-share stays held. Twenty-first-diff and later differences stay closed. Look and tot stay locked.
- Pop stays held. #1128 stays held.
- Size-skew, kurtosis, and other higher moments stay closed.
- Run and sign-run features stay closed.
- The accepted #1186 runner names `tick-volume-abs-change-peak-trough-isolation-htf`. That name is the class screened here. The runner names the class and does not define the series. Peak-trough isolation is how far the largest look-window absolute tick-volume change sits above the second-largest finite change. Isolation is `(peak − second) / peak` when peak is positive, else 0. A tie at the peak leaves isolation at 0. Level is the rolling mean. Floor 0.20, near the EURUSD median ≈0.229. It is not sealed contrast, not sealed margin, not sealed switch, not sealed sign, not separation, and not held order.
- The written size-form hold is versus a sealed size form. Isolation Spearman versus sealed crackle, snap, jerk, accel, max-share, median-gap, size dispersion, size skew, and last-to-mean stayed below 0.995. SIZE_FORM_SEALED_HITS empty. Closest size form was sealed max-share ≈0.701 / 0.611.

## Mechanism
- Live series：sign(window close displacement) × `(peak − second) / peak`.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Peak is the largest absolute change in the look window. Second is the second-largest finite change.
- Sealed #1186 is the rolling mean of the median contrast. Isolation versus sealed contrast Spearman ≈0.5334 / 0.4493 at min_children=8. Not a monotonic rescale.
- Sealed #1184 is the rolling mean of the Michelson margin. Isolation versus sealed margin Spearman ≈0.3176 / 0.0831.
- Sealed #1181 is the rolling mean of the sign switch. Isolation versus sealed switch Spearman ≈−0.0118 / −0.0668.
- Sealed #1179 is the rolling mean of the sign. Isolation versus sealed sign Spearman ≈0.0871 / 0.0382.
- Sealed #1177 is the absolute time gap. Isolation versus sealed separation Spearman ≈−0.0649 / 0.0263.
- Held #1178 is the signed time gap. Isolation versus held order Spearman ≈−0.0490 / 0.0172.
- Level is the rolling mean of that isolation. Floor 0.20.
- `compute_tvacpti_z_level` takes that isolation and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD. Geometry assert GEOM_OK. Modes TvacptiFail / TvacptiClear / TvacptiBoth.
- H1 look=24 is finite. H4 look=12 is also finite for this class.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud H1 probe min_children=8. Local seal, if accepted, reruns min_children=4.
- EURUSD H1：n=8295, median ≈0.2290, std ≈0.1273, IQR ≈0.1765, near-median share ≈0.062. Not nearly constant. p10 ≈0.1031, p90 ≈0.4306.
- XAUUSD H1：n=8285, median ≈0.2081, std ≈0.1049, IQR ≈0.1382, near-median share ≈0.070. Not nearly constant. p10 ≈0.0992, p90 ≈0.3651.
- Probe versus generated maxdiff 0 on both books at min_children=4. Local finite n: EURUSD 8297, XAUUSD 8294. H4 look=12 is finite, EURUSD n=2137, XAUUSD n=2232.
- Raw isolation mean ≈0.2514 on EURUSD and ≈0.2222 on XAUUSD.

## Neighbor gates
Cloud H1 Spearman, min_children=8. Hold if nearly constant, monotonic rescale Spearman ≥0.995 with pair inversion ≤0.01, |Spearman| ≥0.995, near-perfect inverse, or near complement. The hold did not fire against sealed #1186 contrast, sealed #1184 margin, sealed #1181 switch, sealed #1179 sign, sealed #1177 separation, or held #1178 order.
- sealed #1186 contrast ≈0.5334 / 0.4493, inversion ≈0.3118 / 0.3443
- sealed #1184 margin ≈0.3176 / 0.0831, inversion ≈0.3934 / 0.4713
- sealed #1181 switch ≈−0.0118 / −0.0668, inversion ≈0.5043 / 0.5407
- sealed #1179 sign ≈0.0871 / 0.0382, inversion ≈0.4690 / 0.4868
- sealed #1177 separation ≈−0.0649 / 0.0263, inversion ≈0.5217 / 0.4912
- held #1178 order ≈−0.0490 / 0.0172, inversion ≈0.5160 / 0.4942
- sealed peak-lag ≈−0.0722 / −0.0626
- sealed trough-lag ≈0.0085 / −0.0750
- sealed time-centroid ≈0.0048 / −0.0361
- sealed late-share ≈0.0071 / −0.0329
- held early-share ≈−0.0071 / 0.0329
- sealed median-time ≈−0.0318 / −0.0432
- sealed last-to-mean ≈−0.0220 / −0.0361
- held pop share ≈−0.0922 / −0.0624
- sealed peak-lag minus trough-lag ≈−0.0492 / 0.0172
- sealed max-share ≈0.7005 / 0.6113
- sealed median-gap ≈0.1646 / 0.0696
- sealed size dispersion ≈0.5143 / 0.3936
- sealed size skew ≈0.6895 / 0.5715
- sealed crackle size ≈0.2372 / 0.2080
- sealed snap size ≈0.2273 / 0.2095
- sealed jerk size ≈0.2354 / 0.2294
- sealed accel size ≈0.2009 / 0.2103

SHARE_HOLD false. NAMED_HOLD false. SEALED_SIZE_HOLD false. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.

## Cloud screen
Cloud screen is not the seal. Source `local_npz_cache_force_fetch_false`.
Cloud prescreen hits 0/6. EURUSD H1 Fail n_is=134 e_is=−0.0874；Clear n_is=34 e_is=−0.1426；Both n_is=141 e_is=−0.1147. XAUUSD H1 Fail n_is=108 e_is=−0.0010；Clear n_is=25 e_is=−0.0612；Both n_is=113 e_is=−0.0431. No cell cleared n_is≥50 and e_is>0, so the full 24 stayed closed.
`THICK_EDGE_TVACPTIHTF_PRESCREEN_FAIL`.
Best nonpass proxy ≈0.0116%/day on `XAUUSD-TVACPTIHTF-H1-TvacptiFail-L24-M2-R48-TS48`, n_is=108, e_is=−0.0010, e_oos=+0.0275, proxy 0.0001157477947855371, not admitted. No passer cleared 0.611%/day.
Claimable stays 0.2782. ENABLE=false. near_0p61_claim=false. success_claim_3y_100x=false.
Cloud log `research/evidence/_tvacpti_prescreen_run.log` left uncommitted. Probe `lib/a6research/scripts/_probe_tvacpti.py` and probe log left uncommitted. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_peak_trough_isolation_htf_2026_12_12/`.
Runner next family, not opened: `tick-volume-abs-change-peak-trough-floor-isolation-htf`.
Cloud screen SHA `38e39b0844334d4b7a2ed4e518a8f071d2fc41d2`. The screen commit is not moved. This commit records that SHA.
Do not merge. Peak-trough order stays held. Peak-trough contrast stays sealed. Early-share stays held. #1128 and pop stay held. No second tip.

## Local screen
Cloud PRESCREEN_FAIL is not this seal. Local gate figures match the cloud screen. Cloud is still not the seal.
Source `local_npz_cache_force_fetch_false`. Bar hashes `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12` and `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`.
Identity cleared before the screen. Local H1 min_children=4. Live rolling isolation level matches the rebuilt isolation series, maxdiff 0. Live isolation is not sealed contrast: maxdiff ≈0.7833 on EURUSD and ≈0.8265 on XAUUSD. Live isolation is not the sealed Michelson margin: maxdiff ≈0.9502 on EURUSD and ≈0.9794 on XAUUSD. EURUSD n=8297 median ≈0.2288 std ≈0.1272. XAUUSD n=8294 median ≈0.2082 std ≈0.1047. Versus sealed #1186 contrast Spearman ≈0.5318 / 0.4489, inversion ≈0.3183 / 0.3504. Versus sealed #1184 margin ≈0.3163 / 0.0847, inversion ≈0.3919 / 0.4731. Versus sealed #1181 switch ≈−0.0106 / −0.0883, inversion ≈0.5082 / 0.5409. Versus sealed #1179 sign ≈0.0916 / 0.0355, inversion ≈0.4711 / 0.4879. Versus sealed #1177 separation ≈−0.0651 / 0.0261, inversion ≈0.5198 / 0.4919. Versus held #1178 order ≈−0.0470 / 0.0163, inversion ≈0.5174 / 0.4996. The monotonic rescale hold did not fire. Not nearly constant.
Sealed size-form modules stayed below the gate. Closest sealed size form was max-share ≈0.6991 / 0.6126, inversion ≈0.2420 / 0.2862. Change-size dispersion ≈0.5126 / 0.3953. Median-gap ≈0.1634 / 0.0686. Size skew ≈0.6876 / 0.5726.
Local prescreen hits 0/6. EURUSD H1 Fail n_is=134 e_is=−0.0874；Clear n_is=34 e_is=−0.1426；Both n_is=141 e_is=−0.1147. XAUUSD H1 Fail n_is=108 e_is=−0.0010；Clear n_is=25 e_is=−0.0612；Both n_is=113 e_is=−0.0431. No cell cleared n_is≥50 and e_is>0, so the full 24 stayed closed.
`THICK_EDGE_TVACPTIHTF_PRESCREEN_FAIL`.
Best nonpass proxy ≈0.0116%/day on `XAUUSD-TVACPTIHTF-H1-TvacptiFail-L24-M2-R48-TS48`, n_is=108, e_is=−0.0010, e_oos=+0.0275, proxy 0.0001157477947855371, not admitted. No passer cleared 0.611%/day.
Claimable stays 0.2782. ENABLE=false. near_0p61_claim=false. success_claim_3y_100x=false.
Local log `research/evidence/_tvacpti_seal_run.log`. Local recheck log `research/evidence/_tvacpti_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_peak_trough_isolation_htf_2026_12_12/`.
Runner next family, not opened: `tick-volume-abs-change-peak-trough-floor-isolation-htf`.
Cloud screen SHA `38e39b0844334d4b7a2ed4e518a8f071d2fc41d2`. Local seal commit d407111b673826e63c2a3e77f5071e4683269aba. The following commit records this SHA. The seal commit is not moved.
Do not merge. Peak-trough order stays held. Peak-trough contrast stays sealed. Peak-trough margin stays sealed. Peak-trough switch stays sealed. Peak-trough sign stays sealed. Peak-trough separation stays sealed. Early-share stays held. #1128 and pop stay held. Peak-trough floor-isolation stays unopened. No second tip.
