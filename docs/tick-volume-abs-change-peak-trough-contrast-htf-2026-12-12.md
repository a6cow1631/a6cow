# tick-volume-abs-change-peak-trough-contrast-htf — Track 1 TVACPTC

整理時間：2026-12-12 19:55（香港時間 UTC+8）  
Worker：cloud screen · Exness M5  
Branch：`cursor/tick-volume-abs-change-peak-trough-contrast-htf-3a4a`  
Cloud screen：PRESCREEN_FAIL 0／6. Full 24 not opened.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## Upstream
- #1184 TVACPTM：local seal PRESCREEN_FAIL 0／6. Full 24 stayed closed. Accepted head `8b2a8c55155cad78543c7798af815bc72f66011c`
- Seal SHA `22ac2fb62edd35be1fa19e55854cb7b1f47860a7`
- This tip is built from the #1184 head. Held #1178 head `637472d6edff05971a3c9c7733c73e1801aadef3` is not an ancestor. Order-family files are not on this tip.
- #1128 is not an ancestor. #1184 seal `22ac2fb62edd35be1fa19e55854cb7b1f47860a7` is an ancestor. #1181 seal `98f678c75fd6a1e8a8dad46a7609432ed9c59267` is an ancestor.
- Peak-trough margin stays sealed. Peak-trough switch stays sealed. Peak-trough sign stays sealed. Peak-trough separation stays sealed. Peak-trough order stays held and was not reopened. Early-share stays held. Twenty-first-diff and later differences stay closed. Look and tot stay locked.
- Pop stays held. #1128 stays held.
- Size-skew, kurtosis, and other higher moments stay closed.
- Run and sign-run features stay closed.
- The accepted #1184 runner names `tick-volume-abs-change-peak-trough-contrast-htf`. That name is the class screened here. The runner names the class and does not define the series. Michelson contrast of the same two extrema is the sealed margin. Peak-trough contrast is where the look-window median sits between the peak and the trough. Contrast is `(peak + trough − 2 × median) / (peak − trough)` when peak exceeds trough, else 0. Level is the rolling mean. Floor 0.60, near the EURUSD median ≈0.617. It is not sealed margin, not sealed switch, not sealed sign, not separation, and not held order.
- The written size-form hold is versus a sealed size form. Contrast Spearman versus sealed crackle, snap, jerk, accel, max-share, median-gap, size dispersion, size skew, and last-to-mean stayed below 0.995. SIZE_FORM_SEALED_HITS empty. Closest size form was sealed size dispersion ≈0.928 / 0.925.

## Mechanism
- Live series：sign(window close displacement) × `(peak + trough − 2 × median) / (peak − trough)`.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Peak is the largest absolute change in the look window. Trough is the smallest. Median is the median of those finite changes.
- Sealed #1184 is the rolling mean of the Michelson margin. Contrast versus sealed margin Spearman ≈0.3927 / 0.3475 at min_children=8. Not a monotonic rescale.
- Sealed #1181 is the rolling mean of the sign switch. Contrast versus sealed switch Spearman ≈−0.0945 / −0.1738.
- Sealed #1179 is the rolling mean of the sign. Contrast versus sealed sign Spearman ≈0.1632 / 0.1167.
- Sealed #1177 is the absolute time gap. Contrast versus sealed separation Spearman ≈0.0698 / 0.0479.
- Held #1178 is the signed time gap. Contrast versus held order Spearman ≈0.0862 / 0.0782.
- Level is the rolling mean of that contrast. Floor 0.60.
- `compute_tvacptc_z_level` takes that contrast and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD. Geometry assert GEOM_OK. Modes TvacptcFail / TvacptcClear / TvacptcBoth.
- H1 look=24 is finite. H4 look=12 is also finite for this class.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud H1 probe min_children=8. Local seal, if accepted, reruns min_children=4.
- EURUSD H1：n=8295, median ≈0.6169, std ≈0.1517, IQR ≈0.2246, near-median share ≈0.048. Not nearly constant. p10 ≈0.4044, p90 ≈0.8026.
- XAUUSD H1：n=8285, median ≈0.6281, std ≈0.1277, IQR ≈0.1865, near-median share ≈0.058. Not nearly constant. p10 ≈0.4553, p90 ≈0.7837.
- Probe versus generated maxdiff 0 on both books at min_children=4. Local finite n: EURUSD 8297, XAUUSD 8294. H4 look=12 is finite, EURUSD n=2137, XAUUSD n=2232.
- Raw contrast mean ≈0.6080 on EURUSD and ≈0.6229 on XAUUSD.

## Neighbor gates
Cloud H1 Spearman, min_children=8. Hold if nearly constant, monotonic rescale Spearman ≥0.995 with pair inversion ≤0.01, |Spearman| ≥0.995, near-perfect inverse, or near complement. The hold did not fire against sealed #1184 margin, sealed #1181 switch, sealed #1179 sign, sealed #1177 separation, or held #1178 order.
- sealed #1184 margin ≈0.3927 / 0.3475, inversion ≈0.3660 / 0.3815
- sealed #1181 switch ≈−0.0945 / −0.1738, inversion ≈0.5427 / 0.5872
- sealed #1179 sign ≈0.1632 / 0.1167, inversion ≈0.4422 / 0.4589
- sealed #1177 separation ≈0.0698 / 0.0479, inversion ≈0.4761 / 0.4841
- held #1178 order ≈0.0862 / 0.0782, inversion ≈0.4715 / 0.4734
- held early-share ≈−0.0877 / −0.1061
- held pop share ≈−0.0965
- sealed max-share ≈0.9113 / 0.8960
- sealed median-gap ≈0.5421 / 0.5098
- sealed size dispersion ≈0.9279 / 0.9253
- sealed size skew ≈0.8894 / 0.8558
- sealed above-median share ≈−0.0587 / 0.0103
- sealed last-to-mean ≈0.0211 / 0.0476
- sealed crackle size ≈0.2961 / 0.3353
- sealed snap size ≈0.3002 / 0.3375
- sealed jerk size ≈0.3383 / 0.3535
- sealed accel size ≈0.3660 / 0.3924

SHARE_HOLD false. NAMED_HOLD false. SEALED_SIZE_HOLD false. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.

## Cloud screen
Cloud screen is not the seal. Source `local_npz_cache_force_fetch_false`.
Cloud prescreen hits 0/6. EURUSD H1 Fail n_is=135 e_is=−0.0787；Clear n_is=44 e_is=−0.4100；Both n_is=144 e_is=−0.1149. XAUUSD H1 Fail n_is=120 e_is=−0.1092；Clear n_is=32 e_is=−0.3560；Both n_is=128 e_is=−0.1244. No cell cleared n_is≥50 and e_is>0, so the full 24 stayed closed.
`THICK_EDGE_TVACPTCHTF_PRESCREEN_FAIL`.
Best nonpass proxy ≈0.0142%/day on `XAUUSD-TVACPTCHTF-H1-TvacptcFail-L24-M2-R48-TS48`, n_is=120, e_is=−0.1092, e_oos=+0.0397, proxy 0.00014153186569547822, not admitted. No passer cleared 0.611%/day.
Claimable stays 0.2782. ENABLE=false. near_0p61_claim=false. success_claim_3y_100x=false.
Cloud log `research/evidence/_tvacptc_prescreen_run.log` left uncommitted. Probe `lib/a6research/scripts/_probe_tvacptc.py` and probe log left uncommitted. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_peak_trough_contrast_htf_2026_12_12/`.
Runner next family, not opened: `tick-volume-abs-change-peak-trough-isolation-htf`.
Cloud screen SHA `7311decf2bcf03667595dd37d440bf99a509c56c`. The screen commit is not moved. This commit records that SHA.
Do not merge. Peak-trough order stays held. Peak-trough margin stays sealed. Early-share stays held. #1128 and pop stay held. No second tip.
