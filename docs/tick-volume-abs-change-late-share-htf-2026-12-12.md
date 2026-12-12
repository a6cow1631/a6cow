# tick-volume-abs-change-late-share-htf — Track 1 TVACLS

整理時間：2026-12-12 16:11（香港時間 UTC+8）  
Worker：cloud screen · Exness M5  
Branch：`cursor/tick-volume-abs-change-late-share-htf-3a4a`  
Open tip：pending SHA-record head  
Screen commit：`a19db19aaba56cf89caabd38ccbf5a37ae64d8af`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1143 TVACTL：local seal ZERO_FAMILY_EXHAUSTED 0／24；accepted head `697f02183e8bf6dcd687c8c14a2317f11dc8ae79`
- Seal SHA `77f7e22e0675077dfaa4044b8eec990e55890659`
- Merge-base of #1143 stayed `389906e0ffbbbeb07b9e1cba27107420a5b4b91a`
- This tip merge-base equals the #1143 head. Git base equals that head.
- GitHub stack：attach above #1143.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Trough-lag was not reopened. Peak-lag and dir-sign-run were not reopened.
- Dir-sign-run stays a held rename of sealed #1135 stay-run. Turn-density stays closed.
- Held tips stay held, including #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- The trough-lag runner names tick-volume-abs-change-late-share as the next family.

## 機制
- Live series：sign(window close displacement) × share of look-window absolute tick-volume change mass in the later half of the window.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Late share is the later-half sum of `|Δtv|` divided by the window sum.
- Sealed #1143 is the position of the smallest absolute change. Held #1082 is the later-half share of the volume level, not of the absolute change.
- Level is the rolling mean of that late share. Floor 0.52. EURUSD H1 median ≈0.5204. XAUUSD H1 median ≈0.5217.
- `compute_tvacls_z_level` takes the later-half absolute-change share and signs it by the window close displacement.
- Generated level matches the probe series, maxdiff 0.
- Rolling level is not nearly constant. EURUSD n=8295, median ≈0.5204, std ≈0.0542, IQR ≈0.0634, near-median share ≈0.178. XAUUSD n=8285, median ≈0.5217, std ≈0.0555, IQR ≈0.0695, near-median share ≈0.160.
- H1 Spearman versus sealed #1143 ≈−0.223 and ≈−0.217. Versus sealed #1142 ≈0.661 and ≈0.679.
- Versus held #1082 volume-level late share ≈0.830 and ≈0.862. Versus volume-time centroid ≈0.827 and ≈0.857.
- Versus the absolute-change time centroid ≈0.9898 and ≈0.9899. Pair inversion ≈0.0422 and ≈0.0422. Below the rescale gate of Spearman ≥0.995 and inversion ≤0.01.
- Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- Modes：TvaclsFail／TvaclsClear／TvaclsBoth

## 成績
Cloud screen. Not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=125 e_is=−0.0310；Clear n_is=38 e_is=−0.2792；Both n_is=132 e_is=−0.0908。XAUUSD H1 Fail n_is=112 e_is=−0.1460；Clear n_is=31 e_is=−0.2009；Both n_is=119 e_is=−0.1943。 |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVACLSHTF_PRESCREEN_FAIL` |
| 最佳非過閘 | proxy ≈**0.0180%/日** `XAUUSD-TVACLSHTF-H1-TvaclsFail-L24-M2-R48-TS48` n_is=112 e_is=−0.1460 e_oos=+0.0549 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-median-time-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_late_share_htf_2026_12_12/`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Median-time was not opened.  
PRESCREEN_FAIL does not upgrade claimable.  
Screen SHA：`a19db19aaba56cf89caabd38ccbf5a37ae64d8af`. The following commit records this SHA. Cloud screen finished 2026-12-12 16:11 HKT. Runner next family tick-volume-abs-change-median-time-htf was not started.
