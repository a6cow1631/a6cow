# tick-volume-abs-change-median-time-htf — Track 1 TVACMT

整理時間：2026-12-12 16:17（香港時間 UTC+8）  
Worker：cloud screen · Exness M5  
Branch：`cursor/tick-volume-abs-change-median-time-htf-3a4a`  
Open tip：pending SHA-record head  
Screen commit：`273da9391f4639b9c2b5ff38e0cbf0a7f0e70873`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1144 TVACLS：local seal PRESCREEN_FAIL 0／6；accepted head `95c166b5308c0d68a091f553db133f1cedd73f68`
- Seal SHA `7af1191571ab6b449521db4c425cafe734cc1d04`
- Merge-base of #1144 stayed `697f02183e8bf6dcd687c8c14a2317f11dc8ae79`
- This tip merge-base equals the #1144 head. Git base equals that head.
- GitHub stack：attach above #1144.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Late-share was not reopened. Trough-lag, peak-lag, and dir-sign-run were not reopened.
- Dir-sign-run stays a held rename of sealed #1135 stay-run. Turn-density stays closed.
- Held tips stay held, including #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- The late-share runner names tick-volume-abs-change-median-time as the next family.

## 機制
- Live series：sign(window close displacement) × first index where cumulative look-window absolute tick-volume change mass reaches half the window sum, divided by length minus one.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Median time is that half-mass index.
- Sealed #1144 is the later-half share of the same absolute changes.
- Level is the rolling mean of that median time. Floor 0.50. EURUSD H1 median ≈0.4981. XAUUSD H1 median ≈0.5000.
- `compute_tvacmt_z_level` takes the half-mass index and signs it by the window close displacement.
- Generated level matches the probe series, maxdiff 0.
- Rolling level is not nearly constant. EURUSD median ≈0.4981, std ≈0.0569, IQR ≈0.0682, near-median share ≈0.167. XAUUSD median ≈0.5000, std ≈0.0594, IQR ≈0.0758, near-median share ≈0.152.
- H1 Spearman versus sealed #1144 ≈0.9630 and ≈0.9617. Pair inversion ≈0.0757 and ≈0.0788.
- Versus the absolute-change time centroid ≈0.9727 and ≈0.9664. Pair inversion ≈0.0661 and ≈0.0757.
- Versus sealed #1143 ≈−0.193 and ≈−0.187. Versus sealed #1142 ≈0.706 and ≈0.731.
- Versus held #1082 volume-level late share ≈0.775 and ≈0.819. Versus volume-time centroid ≈0.783 and ≈0.822.
- Spearman stayed below 0.995 and pair inversion stayed above 0.01. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- Modes：TvacmtFail／TvacmtClear／TvacmtBoth

## 成績
Cloud screen. Not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=130 e_is=−0.0411；Clear n_is=41 e_is=+0.0473；Both n_is=140 e_is=−0.0812。XAUUSD H1 Fail n_is=109 e_is=−0.0369；Clear n_is=24 e_is=−0.2360；Both n_is=117 e_is=−0.1084。 EURUSD Clear e_is>0 but n_is=41, below the escalate gate. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVACMTHTF_PRESCREEN_FAIL` |
| 最佳非過閘 | proxy ≈**0.0700%/日** `XAUUSD-TVACMTHTF-H1-TvacmtClear-L24-M2-R48-TS48` n_is=24 e_is=−0.2360 e_oos=+0.9210 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-accel-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_median_time_htf_2026_12_12/`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, dir-sign-run, and #1082 volume-level late share stay held with no PR. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Accel was not opened.  
PRESCREEN_FAIL does not upgrade claimable.  
Screen SHA：`273da9391f4639b9c2b5ff38e0cbf0a7f0e70873`. The following commit records this SHA. Cloud screen finished 2026-12-12 16:17 HKT. Runner next family tick-volume-abs-change-accel-htf was not started.
