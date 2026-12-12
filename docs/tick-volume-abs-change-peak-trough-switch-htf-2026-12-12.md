# tick-volume-abs-change-peak-trough-switch-htf — Track 1 TVACPTSW

整理時間：2026-12-12 19:36（香港時間 UTC+8）  
Worker：cloud screen · Exness M5  
Branch：`cursor/tick-volume-abs-change-peak-trough-switch-htf-3a4a`  
Cloud screen：PRESCREEN_FAIL 0／6. Full 24 not opened.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## Upstream
- #1179 TVACPTSNG：local seal ZERO_FAMILY_EXHAUSTED 0／24 after local prescreen 2／6；accepted head `6e572934617cf43be862858ee08bfbf1fa62ceb6`
- Seal SHA `562176ee5c50dd7f98baeb5467059e2b735ab1d7`
- Merge-base of #1179 stayed `e3dcee59f679f93224e5e7db6ed35df9cf2ca9dd`
- This tip is built from the #1179 head. Held #1178 head `637472d6edff05971a3c9c7733c73e1801aadef3` is not an ancestor. Order-family files are not on this tip.
- #1128 is not an ancestor. #1179 seal `562176ee5c50dd7f98baeb5467059e2b735ab1d7` is an ancestor.
- Peak-trough sign stays sealed. Peak-trough separation stays sealed. Peak-trough order stays held and was not reopened. Early-share stays held. Twenty-first-diff and later differences stay closed. Look and tot stay locked.
- Pop stays held. #1128 stays held.
- Size-skew, kurtosis, and other higher moments stay closed.
- Run and sign-run features stay closed.
- The accepted #1179 runner names `tick-volume-abs-change-peak-trough-switch-htf`. That name is the class screened here. The runner names the class and does not define the series. Peak-trough switch is 1 when the current look-window peak-trough sign differs from the previous bar's peak-trough sign, and 0 when the two signs are the same. Level is the rolling mean. Floor 0.08, near the EURUSD median ≈0.0833. It is not sealed sign, not separation, and not held order.
- The written size-form hold is versus a sealed size form. Switch Spearman versus sealed crackle, snap, jerk, and accel size forms stayed far below 0.995. SIZE_FORM_SEALED_HITS empty.

## Mechanism
- Live series：sign(window close displacement) × 1 when the current peak-trough sign differs from the previous bar's peak-trough sign, else 0.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Peak-trough sign is `sign(argmax(|Δtv|) − argmin(|Δtv|))`. Switch is 1 when that sign differs from the previous bar.
- Sealed #1179 is the rolling mean of the sign. Switch versus sealed sign Spearman ≈0.0220 / −0.0295 at min_children=8. Not a monotonic rescale.
- Sealed #1177 is the absolute gap. Switch versus sealed separation Spearman ≈−0.1548 / −0.1978.
- Held #1178 is the signed gap. Switch versus held order Spearman ≈0.0550 / −0.0101.
- Level is the rolling mean of that switch. Floor 0.08.
- `compute_tvacptsw_z_level` takes that switch and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD. Geometry assert GEOM_OK. Modes TvacptswFail / TvacptswClear / TvacptswBoth.
- H1 look=24 is finite. H4 look=12 is also finite for this class.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud H1 probe min_children=8. Local seal, if accepted, reruns min_children=4.
- EURUSD H1：n=8294, median ≈0.0833, std ≈0.0376, IQR ≈0.0417, near-median share ≈0.468. Not nearly constant.
- XAUUSD H1：n=8284, median ≈0.0833, std ≈0.0382, IQR ≈0.0833, near-median share ≈0.472. Not nearly constant.
- Probe versus generated maxdiff 0 on both books at min_children=4. Local finite n: EURUSD 8296, XAUUSD 8293. H4 look=12 is finite, EURUSD n=2136, XAUUSD n=2231.
- Raw switch share ≈0.0801 on EURUSD and ≈0.0844 on XAUUSD.

## Neighbor gates
Cloud H1 Spearman, min_children=8. Hold if nearly constant, monotonic rescale Spearman ≥0.995 with pair inversion ≤0.01, |Spearman| ≥0.995, near-perfect inverse, or near complement. The hold did not fire against sealed #1179 sign, sealed #1177 separation, or held #1178 order.
- sealed #1179 sign ≈0.0220 / −0.0295, inversion ≈0.4794 / 0.5102
- sealed #1177 separation ≈−0.1548 / −0.1978, inversion ≈0.5869 / 0.5920
- held #1178 order ≈0.0550 / −0.0101, inversion ≈0.4694 / 0.5019
- sealed peak-lag minus trough-lag ≈0.0551 / −0.0100
- sealed #1142 peak-lag ≈0.0618 / −0.0024
- sealed #1143 trough-lag ≈−0.0234 / 0.0159
- sealed #1175 time-centroid ≈0.0350 / −0.0538
- sealed #1144 late-share ≈0.0301 / −0.0590
- sealed #1146 median-time ≈0.0518 / −0.0496
- sealed #1141 last-to-mean ≈0.0941 / 0.0011
- held early-share ≈−0.0301 / 0.0590
- held pop share ≈−0.0865 / −0.0227
- held #1082 volume late share ≈−0.0106 / −0.0518
- volume-time centroid ≈−0.0093 / −0.0478
- sealed crackle size ≈−0.0283 / −0.0243
- sealed snap size ≈−0.0314 / −0.0272
- sealed jerk size ≈−0.0265 / −0.0412
- sealed accel size ≈−0.0406 / −0.0529

SHARE_HOLD false. NAMED_HOLD false. SEALED_SIZE_HOLD false. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.

## Cloud screen
Cloud screen is not the seal. Source `local_npz_cache_force_fetch_false`.
Cloud prescreen hits 0/6. EURUSD H1 Fail n_is=14 e_is=+0.3400；Clear n_is=6 e_is=−1.1600；Both n_is=14 e_is=+0.3400. XAUUSD H1 Fail n_is=16 e_is=−0.1120；Clear n_is=8 e_is=+0.0755；Both n_is=16 e_is=−0.1120. No cell cleared n_is≥50 and e_is>0, so the full 24 stayed closed.
`THICK_EDGE_TVACPTSWHTF_PRESCREEN_FAIL`.
Best nonpass proxy ≈0.0255%/day on `XAUUSD-TVACPTSWHTF-H1-TvacptswFail-L24-M2-R48-TS48`, n_is=16, e_is=−0.1120, e_oos=+0.8723, proxy 0.0002550250163019361, not admitted. No passer cleared 0.611%/day.
Claimable stays 0.2782. ENABLE=false. near_0p61_claim=false. success_claim_3y_100x=false.
Cloud log `research/evidence/_tvacptsw_prescreen_run.log` left uncommitted. Probe `lib/a6research/scripts/_probe_tvacptsw.py` and probe log left uncommitted. Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_peak_trough_switch_htf_2026_12_12/`.
Runner next family, not opened: `tick-volume-abs-change-peak-trough-margin-htf`.
Cloud screen SHA `f8194b923f13c5a87b5308473291bab723bb3610`. The screen commit is not moved. This commit records that SHA.
Do not merge. Peak-trough order stays held. Peak-trough sign stays sealed. Early-share stays held. #1128 and pop stay held. No second tip.
