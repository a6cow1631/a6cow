# tick-volume-abs-change-peak-trough-order-htf — Track 1 TVACPTO

整理時間：2026-12-12 19:19（香港時間 UTC+8）  
Worker：cloud screen · Exness M5  
Branch：`cursor/tick-volume-abs-change-peak-trough-order-htf-3a4a`  
Cloud screen：PRESCREEN_FAIL 0／6. Full 24 not opened.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1177 TVACPTS：local seal ZERO_FAMILY_EXHAUSTED 0／24 after local prescreen 1／6；accepted head `e3dcee59f679f93224e5e7db6ed35df9cf2ca9dd`
- Seal SHA `9385fc55dbe0d35a1c581e9d9f57f519fabb980d`
- Merge-base of #1177 stayed `0cb5fc44c01b9df726e8e320ffab5e90d6be347d`
- This tip merge-base equals the #1177 head. Git base equals that head.
- #1128 is not an ancestor. #1177 seal `9385fc55dbe0d35a1c581e9d9f57f519fabb980d` is an ancestor.
- Peak-trough separation was not reopened. Early-share stays held. Twenty-first-diff and later differences stay closed. Look and tot stay locked.
- Pop stays held. #1128 stays held.
- Size-skew, kurtosis, and other higher moments stay closed.
- Run and sign-run features stay closed.
- The sealed separation runner named `tick-volume-abs-change-peak-trough-order-htf`. That name is the class screened here.
- Peak-trough order is the signed index gap between the largest and the smallest look-window absolute tick-volume change, divided by length minus one. Positive when the largest absolute change occurs after the smallest. It is not separation, not peak-lag, and not trough-lag.
- The written size-form hold is versus a sealed size form. Order Spearman versus sealed crackle, snap, jerk, and accel size forms stayed far below 0.995. SIZE_FORM_SEALED_HITS empty.

## 機制
- Live series：sign(window close displacement) × signed index gap between the largest and the smallest look-window absolute tick-volume change, divided by length minus one.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Order is `(argmax(|Δtv|) − argmin(|Δtv|)) / (len−1)`.
- Sealed #1177 is the absolute value of this same raw gap. The rolling order level is not a reprint of the sealed separation level. Absolute-value Spearman versus separation stayed near 0.16.
- Sealed #1142 is the peak index alone. Sealed #1143 is the trough index alone. Order versus each sealed lag stayed below 0.995. The rolling order level equals sealed peak-lag level minus sealed trough-lag level, maxdiff about `2.22e-16`. That difference is not itself a sealed screen. The order screen uses this signed level and the signed z, which neither lag screen uses.
- Level is the rolling mean of that signed gap. Floor −0.01, near the EURUSD median ≈−0.006.
- `compute_tvacpto_z_level` takes that signed gap and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD. Geometry assert GEOM_OK.
- H1 look=24 is finite. H4 look=12 is also finite for this class.
- Modes：TvacptoFail／TvacptoClear／TvacptoBoth
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Cloud H1 probe min_children=8. Local seal, if accepted, reruns min_children=4.
- EURUSD H1：n=8295, median ≈−0.00568, std ≈0.1968, IQR ≈0.2500, near-median share ≈0.0544. Not nearly constant.
- XAUUSD H1：n=8285, median ≈−0.00379, std ≈0.1955, IQR ≈0.2519, near-median share ≈0.0462. Not nearly constant.
- Probe versus generated maxdiff 0 on both books at min_children=4. Local finite n: EURUSD 8297, XAUUSD 8294. H4 look=12 is finite, EURUSD n=2137.

## Neighbor gates
Cloud H1 Spearman, min_children=8. Hold if nearly constant, monotonic rescale Spearman ≥0.995 with pair inversion ≤0.01, near-perfect inverse, or near complement. The hold did not fire versus sealed or held series.
- sealed #1177 separation ≈−0.0498 and ≈−0.0883
- sealed #1142 peak-lag ≈0.7094 and ≈0.7183
- sealed #1143 trough-lag ≈−0.7411 and ≈−0.7073
- sealed #1175 time-centroid ≈0.5802 and ≈0.6125
- sealed #1144 late-share ≈0.5743 and ≈0.6086
- held early-share ≈−0.5743 and ≈−0.6086
- sealed #1146 median-time ≈0.5826 and ≈0.6219
- sealed #1141 last-to-mean ≈0.5009 and ≈0.5084
- held pop share ≈−0.0780 and ≈0.0149
- sealed crackle size ≈0.0130 and ≈−0.0143
- sealed snap size ≈0.0194 and ≈−0.0186
- sealed jerk size ≈0.0277 and ≈−0.0153
- sealed accel size ≈0.0323 and ≈−0.0208

Not nearly constant. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those sealed or held series. The lag-difference identity is recorded above and is not a sealed screen.

## Cloud screen
Cloud screen is not the seal. Source `local_npz_cache_force_fetch_false`.
Prescreen hits 0/6. EURUSD H1 Fail n_is=137 e_is=−0.2082；Clear n_is=28 e_is=+0.1257；Both n_is=141 e_is=−0.1810. XAUUSD H1 Fail n_is=127 e_is=−0.0684；Clear n_is=23 e_is=−0.1728；Both n_is=129 e_is=−0.0691. No cell cleared n_is≥50 and e_is>0, so the full 24 stayed closed.
`THICK_EDGE_TVACPTOHTF_PRESCREEN_FAIL`.
Best nonpass proxy ≈0.0649%/day on `XAUUSD-TVACPTOHTF-H1-TvacptoClear-L24-M2-R48-TS48`, n_is=23, e_is=−0.1728, e_oos=+0.6171, proxy 0.0006494949169814426, not admitted. No passer cleared 0.611%/day.
Claimable stays 0.2782. ENABLE=false. near_0p61_claim=false. success_claim_3y_100x=false.
Evidence directory `research/evidence/thick_edge_tick_volume_abs_change_peak_trough_order_htf_2026_12_12/`.
Runner next family, not opened: `tick-volume-abs-change-peak-trough-sign-htf`.
Screen SHA `44c9a08b35454ed5a83354dbdba8f85f108969fe`. The following commit records that SHA.
Do not merge. Early-share stays held. Peak-trough separation stays sealed. #1128 and pop stay held. No second tip.
