# tick-volume-abs-change-post-peak-share-htf — Track 1 TVACPPS

整理時間：2026-12-12 20:21（香港時間 UTC+8）  
Worker：local desk seal DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-post-peak-share-htf-3a4a`  
Local screen：ZERO_FAMILY_EXHAUSTED 0／24. Prescreen hit 1／6, so the full 24 opened.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not a seal. The local desk ran the screen and the seal. Geometry is not a daily rate.

## Upstream
- #1188 TVACPTI：local seal PRESCREEN_FAIL 0／6. Full 24 stayed closed. Accepted head `2bb5a907661a3dd4da5a18b9302eff78fc081d93`
- Seal SHA `d407111b673826e63c2a3e77f5071e4683269aba`
- This tip is built from the #1188 head. Held #1178 head `637472d6edff05971a3c9c7733c73e1801aadef3` is not an ancestor. Order-family files are not on this tip.
- #1128 is not an ancestor. #1188 seal `d407111b673826e63c2a3e77f5071e4683269aba` is an ancestor.
- The peak-trough family is closed. Floor-isolation stays held and was not reopened. Peak-trough order stays held. Early-share stays held. Twenty-first-diff and later differences stay closed.
- Pop stays held. #1128 stays held.
- Size-skew, kurtosis, and other higher moments stay closed.
- Run and sign-run features stay closed.
- The accepted #1188 runner names only floor-isolation, and that name is held. This class is the next tick-volume class after that closed family. Post-peak share is the absolute tick-volume change mass strictly after the last look-window peak, divided by the window sum. A non-positive window sum scores 0. A peak on the last change scores 0. Level is the rolling mean. Floor 0.45, near the EURUSD median ≈0.448. It is not sealed peak-lag, not sealed late-share, and not a peak-trough gap.
- The written size-form hold is versus a sealed size form. Post-peak-share Spearman versus sealed crackle, snap, jerk, accel, max-share, median-gap, size dispersion, size skew, and last-to-mean stayed below 0.995. SIZE_FORM_SEALED_HITS empty. Closest size form was sealed median-gap ≈−0.293 / −0.379.

## Mechanism
- Live series：sign(window close displacement) × post-peak share.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Peak is the last index whose absolute change equals the window peak. Post-peak share is the sum of absolute changes strictly after that peak, divided by the window sum.
- Sealed #1142 is the peak position. Post-peak share versus sealed peak-lag Spearman ≈−0.8809 / −0.8936 at min_children=8. Not a near-perfect inverse.
- Sealed #1144 is the later-half mass share. Post-peak share versus sealed late-share Spearman ≈−0.3819 / −0.4345.
- Sealed #1175 is the mass-weighted mean index. Post-peak share versus sealed time-centroid Spearman ≈−0.3915 / −0.4440.
- Sealed #1146 is the median-mass time. Post-peak share versus sealed median-time Spearman ≈−0.4354 / −0.4981.
- Sealed #1188 is peak isolation. Post-peak share versus sealed isolation Spearman ≈0.0520 / 0.0441.
- Held #1178 is the signed time gap. Post-peak share versus held order Spearman ≈−0.6062 / −0.6229.
- Level is the rolling mean of that share. Floor 0.45.
- `compute_tvacpps_z_level` takes that share and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD. Geometry assert GEOM_OK. Modes TvacppsFail / TvacppsClear / TvacppsBoth.
- H1 look=24 is finite. H4 look=12 is also finite for this class.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud H1 probe min_children=8. Local seal, if accepted, reruns min_children=4.
- EURUSD H1：n=8295, median ≈0.4485, std ≈0.1181, IQR ≈0.1512, near-median share ≈0.085. Not nearly constant. p10 ≈0.2958, p90 ≈0.6067.
- XAUUSD H1：n=8285, median ≈0.4590, std ≈0.1215, IQR ≈0.1580, near-median share ≈0.080. Not nearly constant. p10 ≈0.2800, p90 ≈0.6068.
- Probe versus generated maxdiff 0 on both books at min_children=4. Local finite n: EURUSD 8297, XAUUSD 8294. H4 look=12 is finite, EURUSD n=2137, XAUUSD n=2232.
- Raw post-peak share mean ≈0.4482 on EURUSD and ≈0.4485 on XAUUSD.

## Neighbor gates
Cloud H1 Spearman, min_children=8. Hold if nearly constant, monotonic rescale Spearman ≥0.995 with pair inversion ≤0.01, |Spearman| ≥0.995, near-perfect inverse, or near complement. The hold did not fire against sealed #1142 peak-lag, sealed #1144 late-share, sealed #1175 time-centroid, sealed #1146 median-time, sealed #1188 isolation, sealed #1186 contrast, sealed #1184 margin, sealed #1181 switch, sealed #1179 sign, sealed #1177 separation, or held #1178 order.
- sealed #1142 peak-lag ≈−0.8809 / −0.8936, inversion ≈0.8585 / 0.8663
- sealed #1144 late-share ≈−0.3819 / −0.4345, inversion ≈0.6298 / 0.6481
- sealed #1175 time-centroid ≈−0.3915 / −0.4440, inversion ≈0.6331 / 0.6514
- sealed #1146 median-time ≈−0.4354 / −0.4981, inversion ≈0.6502 / 0.6728
- sealed #1188 isolation ≈0.0520 / 0.0441, inversion ≈0.4833 / 0.4850
- sealed #1186 contrast ≈−0.0336 / −0.0567, inversion ≈0.5104 / 0.5182
- sealed #1184 margin ≈0.0303 / −0.1087, inversion ≈0.4898 / 0.5364
- sealed #1181 switch ≈−0.0594 / 0.0107, inversion ≈0.5350 / 0.4978
- sealed #1179 sign ≈−0.3525 / −0.3721, inversion ≈0.6264 / 0.6329
- sealed #1177 separation ≈0.0543 / 0.0391, inversion ≈0.4816 / 0.4869
- held #1178 order ≈−0.6062 / −0.6229, inversion ≈0.7173 / 0.7241
- sealed trough-lag ≈0.0683 / 0.0364
- held early-share ≈0.3819 / 0.4345
- sealed last-to-mean ≈−0.3453 / −0.4185
- held pop share ≈0.0581 / −0.0236
- sealed max-share ≈−0.0019 / −0.0187
- sealed median-gap ≈−0.2934 / −0.3786
- sealed size dispersion ≈−0.0157 / −0.0457
- sealed size skew ≈−0.0169 / −0.0233
- sealed crackle size ≈0.0664 / 0.0337
- sealed snap size ≈0.0577 / 0.0274
- sealed jerk size ≈0.0469 / 0.0282
- sealed accel size ≈0.0269 / 0.0187

SHARE_HOLD false. NAMED_HOLD false. SEALED_SIZE_HOLD false. ABS_IDENTITY_HOLD false. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.

## Cloud screen
Cloud screen is not the seal. Source `local_npz_cache_force_fetch_false`.
Cloud prescreen hits 1/6. EURUSD H1 Fail n_is=117 e_is=−0.2386；Clear n_is=23 e_is=+0.0343；Both n_is=121 e_is=−0.2994. XAUUSD H1 Fail n_is=116 e_is=−0.0721；Clear n_is=22 e_is=+0.1448；Both n_is=119 e_is=+0.0041. XAUUSD Both cleared n_is≥50 and e_is>0, so the full 24 opened.
`THICK_EDGE_TVACPPSHTF_ZERO_FAMILY_EXHAUSTED`. Pass 0/24.
Best nonpass proxy ≈0.0671%/day on `XAUUSD-TVACPPSHTF-H1-TvacppsFail-L24-M2-R48-TS48`, n_is=116, e_is=−0.0721, e_oos=+0.1946, proxy 0.0006711586844575828, not admitted. No passer cleared 0.611%/day.
Claimable stays 0.2782. ENABLE=false. near_0p61_claim=false. success_claim_3y_100x=false.
Cloud log `research/evidence/_tvacpps_prescreen_run.log` left uncommitted. Probe `lib/a6research/scripts/_probe_tvacpps.py` and probe log left uncommitted. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_post_peak_share_htf_2026_12_12/`.
Cloud screen SHA `649c6b7d8c5262da4f4669ddaff5f0d90950fcf7`. The cloud screen is not the seal.

## Local screen
Local desk seal on DESKTOP-PKSLKH3. Cloud screen is not the seal.
Identity recheck cleared before the screen. Geometry assert GEOM_OK. Live rolling post-peak share matches the frozen last-peak rebuild, maxdiff 0. Sealed peak-lag, late-share, and isolation rebuilds match those sealed modules, maxdiff 0. Live level differs from sealed peak-lag, late-share, time-centroid, median-time, isolation, contrast, and margin. Strategy calls `compute_tvacpps_z_level(bars, look)`. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782. Floor 0.45. LOOK_H1=24. LOOK_H4=12.

Local H1 resample min_children=4. Seed 1190. EURUSD n=8297, median ≈0.448718, std ≈0.118155, IQR ≈0.151801, near-median ≈0.086296, mean level ≈0.448301. XAUUSD n=8294, median ≈0.458722, std ≈0.121510, IQR ≈0.158047, near-median ≈0.078490, mean level ≈0.448062. Nearly constant did not fire. H4 finite n: EURUSD 2137, XAUUSD 2232.

Hold if |Spearman| ≥0.995 or pair inversion ≤0.01 or ≥0.99, or a near-perfect inverse, complement, nearly constant level, or sealed size-form hold. NAMED_HOLDS []. NEIGHBOR_HOLDS []. SEALED_SIZE_HOLDS []. SCREEN_OK True.
- Local H1 versus sealed #1142 peak-lag Spearman ≈−0.881365 / −0.893734, inversion ≈0.860875 / 0.866657. Versus 1−peak-lag ≈0.881370 / 0.893753, inversion ≈0.138914 / 0.133223. Not a near-perfect inverse.
- Versus sealed #1144 late-share ≈−0.379444 / −0.435672, inversion ≈0.629600 / 0.651600. Versus held early-share ≈0.379444 / 0.435672.
- Versus sealed #1175 time-centroid ≈−0.389038 / −0.445186. Versus sealed #1146 median-time ≈−0.432698 / −0.498833.
- Versus sealed #1188 isolation ≈0.049346 / 0.046836. Versus sealed #1186 contrast ≈−0.032218 / −0.053505. Versus sealed #1184 margin ≈0.032179 / −0.107281. Versus sealed #1181 switch ≈−0.075685 / 0.005486. Versus sealed #1179 sign ≈−0.355296 / −0.372754. Versus sealed #1177 separation ≈0.054784 / 0.038291. Versus held #1178 order ≈−0.606300 / −0.623652, inversion ≈0.717876 / 0.726527.
- Versus sealed trough-lag ≈0.067222 / 0.037801. Versus sealed last-to-mean ≈−0.343783 / −0.419712. Versus held pop share ≈0.055781 / −0.022747. Closest sealed size form was median-gap ≈−0.291502 / −0.376954.
- Peak-lag uses the first window peak. Post-peak share uses the last index equal to the peak. Last-peak versus first-peak share maxdiff ≈0.076594 on EURUSD and 0 on XAUUSD. The standing rescale hold stayed clear on both books.

Local prescreen hits **1／6**. EURUSD H1 Fail n_is=117 e_is=−0.2386；Clear n_is=23 e_is=+0.0343；Both n_is=121 e_is=−0.2994. XAUUSD H1 Fail n_is=116 e_is=−0.0721；Clear n_is=22 e_is=+0.1448；Both n_is=119 e_is=+0.0041. Full 24 opened because XAUUSD Both has n_is≥50 and e_is>0.

Status：`THICK_EDGE_TVACPPSHTF_ZERO_FAMILY_EXHAUSTED` **0／24**. Declared 24. Best nonpass proxy ≈**0.0671%/day** on `XAUUSD-TVACPPSHTF-H1-TvacppsFail-L24-M2-R48-TS48`, n_is=116, e_is=−0.0721, e_oos=+0.1946, proxy 0.0006711586844575828, not admitted. Claimable stays 0.2782. ENABLE=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_tvacpps_seal_run.log`. Local recheck log `research/evidence/_tvacpps_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_post_peak_share_htf_2026_12_12/`.

Runner next family, not opened：`tick-volume-abs-change-half-window-size-ratio-htf`. Half-window size ratio stays unopened. Floor-isolation, order, early-share, #1128, and pop stay held.
Local seal commit e56c356f345e8ca2a81a88a829a77f8737d2bd02. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal. Half-window size ratio stays unopened.
