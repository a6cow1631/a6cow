# tick-volume-abs-change-rise-run-htf — Track 1 TVACRR

整理時間：2026-12-12 14:32（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-rise-run-htf-3a4a`  
Open tip：`a5368d19c46fe1ea5e9033a4f2db52784e515ae7`  
Screen commit：`88babdaee690ac7bcd078b5656f417af146d8aea`  
Seal SHA：`0d5cd1953d41c1fa95ddc0adeb30d651a0603f03`  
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
- Level is the rolling mean of that abs-change-rise-run. Floor 0.11. Local EURUSD H1 median ≈0.1128. Local XAUUSD H1 median ≈0.1163.
- `compute_tvacrr_z_level` builds `prev = abs(tv[j−1]−tv[j−2])` and `cur = abs(tv[j]−tv[j−1])` and extends the run when `cur > prev`. The strategy calls that series at line 577.
- Local rolling level is not nearly constant. EURUSD n=8297, median ≈0.1128, std ≈0.0241, IQR ≈0.0313, near-median share ≈0.341. XAUUSD n=8294, median ≈0.1163, std ≈0.0258, IQR ≈0.0295, near-median share ≈0.379. Neither book meets the nearly-constant hold.
- Local H1 Spearman versus sealed #1130 ≈0.5027 on EURUSD and ≈0.5037 on XAUUSD. Pair inversion ≈31.6% and ≈31.9%.
- Versus sealed #1123 signed change-rise-run ≈0.1981 and ≈0.1865. Pair inversion ≈42.9% and ≈42.6%.
- Versus sealed #1125 signed change-rise-share ≈0.0683 and ≈0.1660. Pair inversion ≈48.0% and ≈43.8%.
- Versus sealed #1127 ≈0.0086 and ≈−0.0157. Pair inversion ≈50.0% and ≈50.4%.
- Not a monotonic rescale and not a near-perfect inverse. Screen proceeds.
- Modes：TvacrrFail／TvacrrClear／TvacrrBoth

## 成績
Local rerun. Cloud PRESCREEN_FAIL 0/6 is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=109 e_is=−0.1927；Clear n_is=30 e_is=−0.3257；Both n_is=120 e_is=−0.1978。XAUUSD H1 Fail n_is=120 e_is=−0.0861；Clear n_is=37 e_is=−0.0314；Both n_is=126 e_is=−0.0371。All six cells have e_is≤0. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVACRRHTF_PRESCREEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.0609%/日**（EURUSD H1 TvacrrBoth，n_is=120，e_is=−0.1978，e_oos=+0.1529；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-fall-share-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_rise_run_htf_2026_12_12/`  
local run log：`research/evidence/_tvacrr_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false.  
Seal SHA：`0d5cd1953d41c1fa95ddc0adeb30d651a0603f03`. The following commit records this SHA. Local seal finished 2026-12-12 14:32 HKT. Runner next family tick-volume-abs-change-fall-share-htf was not started. #1128 stays held.
