# tick-volume-abs-change-peak-trough-separation-htf — Track 1 TVACPTS

整理時間：2026-12-12 19:09（香港時間 UTC+8）  
Worker：cloud screen · Exness M5  
Branch：`cursor/tick-volume-abs-change-peak-trough-separation-htf-3a4a`  
Cloud result：ZERO_FAMILY_EXHAUSTED 0／24 after prescreen 1／6.  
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
Cloud probe on the sealed wave32 books. H1 resample min_children=8 for the gate check. Local expected n uses min_children=4.
- EURUSD H1 probe：n=8295, median ≈0.3939, std ≈0.1132, IQR ≈0.1629, near-median share ≈0.072. Not nearly constant.
- XAUUSD H1 probe：n=8285, median ≈0.3807, std ≈0.1024, IQR ≈0.1326, near-median share ≈0.083. Not nearly constant.
- Local expected finite n：EURUSD 8297, XAUUSD 8294. Probe vs generated maxdiff 0.

## Neighbor gates
Cloud H1 Spearman, min_children=8. Every listed Spearman stayed far below 0.995. No inverse and no complement.
- sealed #1142 peak-lag ≈−0.0562 / −0.0538
- sealed #1143 trough-lag ≈0.0258 / 0.0825
- sealed #1175 time-centroid ≈−0.0143 / −0.0443
- sealed #1144 late-share ≈−0.0157 / −0.0507
- sealed #1146 median-time ≈−0.0208 / −0.0473
- sealed #1141 last-to-mean ≈0.0108 / 0.0356
- held pop share ≈−0.0354 / −0.0712
- held #1082 volume late share ≈0.0179 / −0.0351
- volume-time centroid ≈0.0150 / −0.0357
- held early-share ≈0.0157 / 0.0507
- sealed crackle size ≈−0.0429 / −0.0582
- sealed snap size ≈−0.0338 / −0.0601
- sealed jerk size ≈−0.0308 / −0.0602
- sealed accel size ≈−0.0206 / −0.0586

Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.

## Cloud screen
Source `local_npz_cache_force_fetch_false`. Bar hashes `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12` and `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`.
Prescreen hits 1/6. XAUUSD H1 Both n_is=107 e_is=+0.0058 cleared n_is≥50 and e_is>0, so the full 24 opened.
Full 24 pass 0/24. `THICK_EDGE_TVACPTSHTF_ZERO_FAMILY_EXHAUSTED`.
Best nonpass proxy ≈0.0881%/day on `XAUUSD-TVACPTSHTF-H1-TvacptsBoth-L24-M2-R48-TS48`, n_is=107, e_is=+0.0058, e_oos=+0.2740, proxy 0.0008812992064209464, not admitted.
Runner next family, not opened: `tick-volume-abs-change-peak-trough-order-htf`.
Untracked probes `_probe_tvacpts.py` and `_probe_tvaces.py`, probe logs, and the cloud prescreen log left uncommitted.
Screen SHA `8920870213586332bc2c897c32565f150dd40eb6`. The following commit records that SHA.
