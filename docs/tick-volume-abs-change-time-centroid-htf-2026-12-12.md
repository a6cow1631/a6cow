# tick-volume-abs-change-time-centroid-htf — Track 1 TVACTC

整理時間：2026-12-12 18:59（香港時間 UTC+8）  
Worker：cloud screen · Exness M5  
Branch：`cursor/tick-volume-abs-change-time-centroid-htf-3a4a`  
Cloud result：ZERO_FAMILY_EXHAUSTED 0／24 after prescreen 2／6.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud ZERO_FAMILY_EXHAUSTED is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1174 TVAC20：local seal PRESCREEN_FAIL 0／6；full 24 stayed closed；accepted head `cbdce2f570d94ec0b8689790980233a6671e07be`
- Seal SHA `83ef23f5079069b2ed9ccba895ad4d0986833a6c`
- Merge-base of #1174 stayed `cd318369ad56609ef23c4a5d334ef6f183038a62`
- This tip merge-base equals the #1174 head. Git base equals that head.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Twentieth-diff was not reopened. Twenty-first-diff and later differences of this absolute tick-volume series stay closed under locked H1 look=24 and tot≥3.
- Pop stays held. #1128 stays held.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- Run and sign-run features stay closed.
- Time centroid is the mass-weighted mean index of absolute tick-volume changes. It is not a rename or rescale of sealed #1146 median-time, sealed #1144 late-share, sealed #1143, sealed #1142, sealed #1141, sealed #1174, held pop share, held #1082, or the volume-time centroid.
- The written size-form hold is versus a sealed size form. The centroid level Spearman versus sealed crackle, snap, jerk, and accel size forms stayed far below 0.995. SIZE_FORM_SEALED_HITS empty.

## 機制
- Live series：sign(window close displacement) × mass-weighted mean index of look-window absolute tick-volume changes, divided by length minus one.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Time centroid is `sum(k × |Δtv[k]|) / sum(|Δtv|) / (len−1)`.
- Sealed #1146 is the half-mass index of the same absolute changes. Sealed #1144 is the later-half share of the same absolute changes.
- Level is the rolling mean of that index. Floor 0.50.
- `compute_tvactc_z_level` takes that index and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD. Geometry assert GEOM_OK.
- H1 look=24 is finite. H4 look=12 is also finite for this class.
- Modes：TvactcFail／TvactcClear／TvactcBoth
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud probe on the sealed wave32 books. H1 resample min_children=8 for the gate check. Local expected n uses min_children=4.
- EURUSD H1 probe：n=8295, median ≈0.4992, std ≈0.0368, IQR ≈0.0440, near-median share ≈0.253. Not nearly constant.
- XAUUSD H1 probe：n=8285, median ≈0.5000, std ≈0.0374, IQR ≈0.0463, near-median share ≈0.233. Not nearly constant.
- Local expected finite n：EURUSD 8297, XAUUSD 8294. Probe vs generated maxdiff 0.

## Neighbor gates
Cloud H1 Spearman / pair inversion, min_children=8. Spearman stayed below 0.995. Late-share Spearman was ≈0.9898 / 0.9899, and pair inversion was ≈0.0422 on both books, above 0.01.
- sealed #1146 median-time ≈0.9727 / 0.9664
- sealed #1144 late-share ≈0.9898 / 0.9899, inversion ≈0.0422 / 0.0422
- sealed #1143 trough-lag ≈−0.222 / −0.214
- sealed #1142 peak-lag ≈0.674 / 0.692
- sealed #1141 last-to-mean ≈0.854 / 0.850
- sealed #1174 twentieth-diff ≈0.051 / 0.018
- held pop share ≈−0.031 / −0.039
- held #1082 volume late share ≈0.826 / 0.860
- volume-time centroid ≈0.834 / 0.865
- sealed crackle size ≈0.082 / 0.025
- sealed snap size ≈0.082 / 0.021
- sealed jerk size ≈0.084 / 0.027
- sealed accel size ≈0.070 / 0.029

Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.

## Cloud screen
Source `local_npz_cache_force_fetch_false`. Bar hashes `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12` and `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`.
Prescreen hits 2/6. EURUSD H1 Fail n_is=121 e_is=+0.0741. EURUSD H1 Both n_is=129 e_is=+0.0046. Both cleared n_is≥50 and e_is>0, so the full 24 opened.
Full 24 pass 0/24. `THICK_EDGE_TVACTCHTF_ZERO_FAMILY_EXHAUSTED`.
Best nonpass proxy ≈0.0326%/day on `GBPUSD-TVACTCHTF-H1-TvactcClear-L24-M2-R48-TS48`, n_is=26, e_is=−0.2302, e_oos=+0.4434, proxy 0.000325756190818071, not admitted.
Runner next family, not opened: `tick-volume-abs-change-early-share-htf`.
Untracked probe `_probe_tvactc.py`, probe log, and cloud prescreen log left uncommitted.
Screen SHA `64918c9020446cf73919fc760925d40576ba18eb`. The following commit records that SHA.
