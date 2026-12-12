# tick-volume-abs-change-rise-run-htf — Track 1 TVACRR

整理時間：2026-12-12 14:34（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-rise-run-htf-3a4a`  
Open tip：recorded by the following commit  
Screen commit：`88babdaee690ac7bcd078b5656f417af146d8aea`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1130 TVACRS：PRESCREEN_FAIL 0／6；accepted head `bc810f3470bc733042ffa65d0b73d27d5786d363`
- Seal SHA `13a34f13bcf69afbafba9f48e5467ed77d8a960d`
- Merge-base equals that #1130 head. Git base equals that head.
- GitHub stack：attach above #1130. Accepted only after the merge-base check.
- #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- #1130 stays sealed. #1117 and #1107 stay held unsealed.
- Banned or held names were not reopened.

## 機制
- Live series：sign(window close displacement) × longest consecutive rise of the absolute tick-volume change, divided by look length.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. An absolute-change rise is `|Δtv[j]| > |Δtv[j−1]|`. This is not sealed #1130, which counts the fraction of those rises. This is not sealed #1123, which counts a longest rise of the signed change series.
- Level is the rolling mean of that abs-change-rise-run. Floor 0.11. EURUSD H1 median ≈0.1128. XAUUSD H1 median ≈0.1163.
- `compute_tvacrr_z_level` builds `prev = abs(tv[j−1]−tv[j−2])` and `cur = abs(tv[j]−tv[j−1])` and extends the run when `cur > prev`. The strategy calls that series at line 577.
- Rolling level is not nearly constant. EURUSD std ≈0.0241, IQR ≈0.0313, near-median share ≈0.344. XAUUSD std ≈0.0259, IQR ≈0.0295, near-median share ≈0.377.
- H1 Spearman versus sealed #1130 ≈0.5040 on EURUSD and ≈0.5092 on XAUUSD. Pair inversion ≈31.4% and ≈31.4%.
- Versus sealed #1125 signed change-rise-share ≈0.0738 and ≈0.1653. Pair inversion ≈47.5% and ≈44.2%.
- Versus sealed #1127 ≈0.0037 and ≈−0.0127. Pair inversion ≈49.8% and ≈50.4%.
- Versus #1123 ≈0.2071 and ≈0.1678. Versus size memory ≈0.1641 and ≈0.2574. Versus size rank ≈0.0196 and ≈0.1164. Versus change-sign persist ≈0.0310 and ≈0.0356.
- Not a monotonic rescale and not a near-perfect inverse. Screen proceeds.
- Modes：TvacrrFail／TvacrrClear／TvacrrBoth

## 成績
Cloud screen. Not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=109 e_is=−0.1927；Clear n_is=30 e_is=−0.3257；Both n_is=120 e_is=−0.1978。XAUUSD H1 Fail n_is=120 e_is=−0.0861；Clear n_is=37 e_is=−0.0314；Both n_is=126 e_is=−0.0371。All six cells have e_is≤0. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVACRRHTF_PRESCREEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.0609%/日**（EURUSD H1 TvacrrBoth，n_is=120，e_is=−0.1978，e_oos=+0.1529；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-fall-share-htf`（本席未開。After this tip is held, the next check is whether fall share is nearly the complement of sealed #1130.） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_rise_run_htf_2026_12_12/`  
cloud run log：`research/evidence/_tvacrr_prescreen_run.log`
