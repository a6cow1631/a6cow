# tick-volume-abs-change-peak-trough-separation-htf — Track 1 TVACPTS

整理時間：2026-12-12 19:16（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-peak-trough-separation-htf-3a4a`  
Local seal：ZERO_FAMILY_EXHAUSTED 0／24 after prescreen 1／6.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud ZERO_FAMILY_EXHAUSTED is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1175 TVACTC：local seal ZERO_FAMILY_EXHAUSTED 0／24 after local prescreen 2／6；accepted head `0cb5fc44c01b9df726e8e320ffab5e90d6be347d`
- Seal SHA `3dad44300f4f1a21c2035927602556c26252da9f`
- Merge-base of #1175 stayed `cbdce2f570d94ec0b8689790980233a6671e07be`
- This tip merge-base equals the #1175 head. Git base equals that head.
- #1128 is not an ancestor. #1175 seal `3dad44300f4f1a21c2035927602556c26252da9f` is an ancestor.
- Time-centroid was not reopened. Early-share stays held as the complement of sealed #1144. Twenty-first-diff and later differences stay closed. Look and tot stay locked.
- Pop stays held. #1128 stays held.
- Size-skew, kurtosis, and other higher moments stay closed.
- Run and sign-run features stay closed.
- The sealed time-centroid runner named early-share. That name was not used, because the early-share hold was accepted and early-share must not be reopened.
- Peak-trough separation is the absolute index gap between the largest and the smallest look-window absolute tick-volume change, divided by length minus one. It is not peak-lag, not trough-lag, not time-centroid, and not early-share.
- The written size-form hold is versus a sealed size form. Separation Spearman versus sealed crackle, snap, jerk, and accel size forms stayed far below 0.995. SIZE_FORM_SEALED_HITS empty.

## 機制
- Live series：sign(window close displacement) × absolute index gap between the largest and the smallest look-window absolute tick-volume change, divided by length minus one.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Separation is `abs(argmax(|Δtv|) − argmin(|Δtv|)) / (len−1)`.
- Sealed #1142 is the peak index alone. Sealed #1143 is the trough index alone.
- Level is the rolling mean of that gap. Floor 0.39.
- `compute_tvacpts_z_level` takes that gap and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD. Geometry assert GEOM_OK.
- H1 look=24 is finite. H4 look=12 is also finite for this class.
- Modes：TvacptsFail／TvacptsClear／TvacptsBoth
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Local H1 resample min_children=4. Cloud probe used min_children=8 and is not the seal figure.
- EURUSD H1：n=8297, median ≈0.3939, std ≈0.1132, IQR ≈0.1629, near-median share ≈0.0721. Not nearly constant.
- XAUUSD H1：n=8294, median ≈0.3807, std ≈0.1024, IQR ≈0.1326, near-median share ≈0.0839. Not nearly constant.
- Probe versus generated maxdiff 0 on both books. H4 look=12 is finite, EURUSD n=2137, XAUUSD n=2232.

## Neighbor gates
Local H1 Spearman and sampled pair inversion, seed 1177, min_children=4. Hold if |Spearman| ≥0.995 or pair inversion ≤0.01 or ≥0.99. The hold did not fire. Complements stayed inside the gates.
- sealed #1175 time-centroid ≈−0.014484 / 0.501906 and ≈−0.044626 / 0.514157
- sealed #1146 median-time ≈−0.020875 / 0.506818 and ≈−0.047444 / 0.519046
- sealed #1144 late-share ≈−0.015889 / 0.504264 and ≈−0.050985 / 0.517068
- held early-share ≈0.015889 / 0.495736 and ≈0.050985 / 0.482932
- sealed #1143 trough-lag ≈0.026073 / 0.487707 and ≈0.081120 / 0.468835
- sealed #1142 peak-lag ≈−0.057142 / 0.518502 and ≈−0.053369 / 0.516412
- sealed #1141 last-to-mean ≈0.010681 / 0.496288 and ≈0.034857 / 0.487751
- held pop share ≈−0.035649 / 0.512255 and ≈−0.067098 / 0.525726
- held #1082 volume late share ≈0.018403 / 0.490669 and ≈−0.035682 / 0.512550
- volume-time centroid ≈0.015379 / 0.491923 and ≈−0.036363 / 0.512751
- sealed crackle size ≈−0.043068 / 0.505719 and ≈−0.059415 / 0.518223
- sealed snap size ≈−0.034024 / 0.505017 and ≈−0.061048 / 0.518825
- sealed jerk size ≈−0.031108 / 0.505368 and ≈−0.060797 / 0.516064
- sealed accel size ≈−0.021107 / 0.499699 and ≈−0.059500 / 0.517671

HOLD_BOOKS [], NEIGHBOR_HOLDS [], SIZE_FORM_SEALED_HITS []. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.

## Local screen
Cloud ZERO_FAMILY_EXHAUSTED is not this seal. Local gate figures match the cloud screen. Cloud is still not the seal.
Source `local_npz_cache_force_fetch_false`. Bar hashes `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12` and `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`.
Local prescreen hits 1/6. EURUSD H1 Fail n_is=114 e_is=−0.0274；Clear n_is=29 e_is=−0.4927；Both n_is=117 e_is=−0.0792. XAUUSD H1 Fail n_is=103 e_is=−0.0297；Clear n_is=28 e_is=−0.0663；Both n_is=107 e_is=+0.0058. XAUUSD Both cleared n_is≥50 and e_is>0, so the full 24 opened.
Full 24 pass 0/24. `THICK_EDGE_TVACPTSHTF_ZERO_FAMILY_EXHAUSTED`.
Best nonpass proxy ≈0.0881%/day on `XAUUSD-TVACPTSHTF-H1-TvacptsBoth-L24-M2-R48-TS48`, n_is=107, e_is=+0.0058, e_oos=+0.2740, proxy 0.0008812992064209464, not admitted. No passer cleared 0.611%/day.
Claimable stays 0.2782. ENABLE=false. near_0p61_claim=false. success_claim_3y_100x=false.
Local log `research/evidence/_tvacpts_seal_run.log`. Local recheck log `research/evidence/_tvacpts_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_peak_trough_separation_htf_2026_12_12/`.
Runner next family, not opened: `tick-volume-abs-change-peak-trough-order-htf`.
Cloud screen SHA `8920870213586332bc2c897c32565f150dd40eb6`. Local seal commit `9385fc55dbe0d35a1c581e9d9f57f519fabb980d`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Early-share stays held. Peak-trough-order stays unopened until this seal is accepted. #1128 and pop stay held. Time-centroid stays sealed. No second tip.
