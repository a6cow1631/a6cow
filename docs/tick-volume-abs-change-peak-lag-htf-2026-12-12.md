# tick-volume-abs-change-peak-lag-htf — Track 1 TVACPL

整理時間：2026-12-12 15:58（香港時間 UTC+8）  
Worker：cloud screen · Exness M5  
Branch：`cursor/tick-volume-abs-change-peak-lag-htf-3a4a`  
Screen commit：`72ce5a9ed86afc4f781896f979c236eda2010357`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1141 TVACLTM：local seal ZERO_FAMILY_EXHAUSTED 0／24；accepted head `d17cc71cdce08c32553656528fd0eea7acb82d41`
- Seal SHA `2f33d4d6efc9ede3ff37bd550634c874cdd907fb`
- Merge-base of #1141 stayed `2299441038979c7e733f8c10a11f5566c357d459`
- This tip merge-base equals the #1141 head. Git base equals that head.
- GitHub stack：attach above #1141.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Last-to-mean and lag-4 memory were not reopened.
- Turn-density was not opened. It stays a closed rename of sealed #1133.
- Held tips stay held, including #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- Volume-level flat share stays closed. It is the held flat-share family.

## 機制
- Live series：sign(window close displacement) × position of the largest look-window absolute tick-volume change, divided by window length minus one.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Lag is `argmax(|Δtv|) / (len−1)`.
- Sealed #1141 is the last absolute change divided by the window mean. Sealed #1138 is the largest absolute change divided by the window sum.
- Level is the rolling mean of that peak lag. Floor 0.49. Wave32 EURUSD H1 median ≈0.4886. XAUUSD H1 median ≈0.4943.
- `compute_tvacpl_z_level` matches the probe series. Generated level maxdiff 0 on EURUSD H1.
- Rolling level is not nearly constant. EURUSD median ≈0.4886, std ≈0.1287, IQR ≈0.1477, near-median share ≈0.143. XAUUSD median ≈0.4943, std ≈0.1341, IQR ≈0.1648, near-median share ≈0.101.
- H1 Spearman versus sealed #1141 ≈0.585 / 0.627. Versus sealed #1140 ≈−0.080 / 0.005. Versus sealed #1139 ≈0.475 / 0.535. Versus sealed change-size rank ≈0.446 / 0.487. All below the 0.995 rescale gate.
- Not a monotonic rescale, not a near-perfect inverse, and not a near complement of the sealed series checked.
- Modes：TvacplFail／TvacplClear／TvacplBoth

## 成績
Cloud screen. Not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=103 e_is=−0.0854；Clear n_is=45 e_is=−0.2252；Both n_is=113 e_is=−0.1346。XAUUSD H1 Fail n_is=109 e_is=−0.0485；Clear n_is=45 e_is=−0.3958；Both n_is=115 e_is=−0.1374。All six cells e_is≤0. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVACPLHTF_PRESCREEN_FAIL` |
| 最佳非過閘 | proxy ≈**0.0319%/日** `XAUUSD-TVACPLHTF-H1-TvacplClear-L24-M2-R48-TS48` n_is=45 e_is=−0.3958 e_oos=+0.2598 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-dir-sign-run-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_peak_lag_htf_2026_12_12/`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, and nonzero-diff run stay held with no PR. This screen does not reopen them. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Dir-sign-run was not opened.  
PRESCREEN_FAIL does not upgrade claimable.  
Screen SHA：`72ce5a9ed86afc4f781896f979c236eda2010357`. The following commit records this SHA. Cloud screen finished 2026-12-12 15:58 HKT. Runner next family tick-volume-abs-change-dir-sign-run-htf was not started.
