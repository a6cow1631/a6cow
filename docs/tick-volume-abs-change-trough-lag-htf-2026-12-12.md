# tick-volume-abs-change-trough-lag-htf — Track 1 TVACTL

整理時間：2026-12-12 16:10（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-trough-lag-htf-3a4a`  
Open tip：`3da2261561a832790c1fdc822c9288d246a27903`  
Screen commit：`5b74fd753ab891eccd94dc931557a57e9e0df87c`  
Seal SHA：`77f7e22e0675077dfaa4044b8eec990e55890659`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud ZERO_FAMILY_EXHAUSTED is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1142 TVACPL：local seal PRESCREEN_FAIL 0／6；accepted head `389906e0ffbbbeb07b9e1cba27107420a5b4b91a`
- Seal SHA `47a79d85942838af4e3efa5dff70ff5b0a0fde4b`
- Merge-base of #1142 stayed `d17cc71cdce08c32553656528fd0eea7acb82d41`
- This tip merge-base equals the #1142 head. Git base equals that head.
- GitHub stack：attach above #1142.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Peak-lag was not reopened. Last-to-mean and lag-4 memory were not reopened.
- Dir-sign-run stays a held rename of sealed #1135 stay-run. Turn-density stays closed.
- Held tips stay held, including #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- The peak-lag runner list ended at dir-sign-run. Trough-lag is the next unused abs-change mechanism.

## 機制
- Live series：sign(window close displacement) × position of the smallest look-window absolute tick-volume change, divided by window length minus one.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Lag is `argmin(|Δtv|) / (len−1)`.
- Sealed #1142 is the position of the largest absolute change. Sealed #1138 is the largest absolute change divided by the window sum.
- Level is the rolling mean of that trough lag. Floor 0.50. Local EURUSD H1 median ≈0.4962. Local XAUUSD H1 median ≈0.4962.
- `compute_tvactl_z_level` takes `argmin(|Δtv|) / (len−1)` and signs it by the window close displacement. The strategy calls that series at line 567.
- Local rolling level is not nearly constant. EURUSD n=8297, median ≈0.4962, std ≈0.1324, IQR ≈0.1610, near-median share ≈0.128. XAUUSD n=8294, median ≈0.4962, std ≈0.1305, IQR ≈0.1510, near-median share ≈0.116. Neither book meets the nearly-constant hold.
- Local H1 Spearman versus sealed #1142 ≈−0.1146 on EURUSD and ≈−0.0804 on XAUUSD. Pair inversion ≈53.8% and ≈52.8%. Versus 1−#1142 ≈0.1146 and ≈0.0805.
- Versus sealed #1141 ≈−0.1932 and ≈−0.1428. Versus minus #1141 ≈0.1932 and ≈0.1428.
- Versus sealed #1140 ≈0.0146 and ≈0.0459. Versus sealed #1139 ≈−0.1901 and ≈−0.1386. Versus sealed #1138 ≈−0.0969 and ≈−0.0656.
- Versus sealed #1135 stay-run ≈0.0090 and ≈−0.0641. Versus 1−#1135 ≈−0.0089 and ≈0.0641.
- Versus sealed change-size rank ≈−0.3156 and ≈−0.2781. Pair inversion ≈61.3% and ≈59.8%. Versus 1−change-size rank ≈0.3155 and ≈0.2780.
- |Spearman| versus the named sealed series is below 0.995. Inversion is not near zero and not near 100%. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series. Local seal proceeds.
- Modes：TvactlFail／TvactlClear／TvactlBoth

## 成績
Local rerun. Cloud ZERO_FAMILY_EXHAUSTED is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=114 e_is=−0.2148；Clear n_is=51 e_is=+0.1068；Both n_is=123 e_is=−0.1350。XAUUSD H1 Fail n_is=110 e_is=+0.0441；Clear n_is=38 e_is=−0.2630；Both n_is=114 e_is=−0.0247。 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_TVACTLHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘 | proxy ≈**0.0253%/日** `XAUUSD-TVACTLHTF-H4-TvactlBoth-L12-M1-R18-TS18` n_is=67 e_is=−0.1588 e_oos=+0.0847 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-late-share-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_trough_lag_htf_2026_12_12/`  
local run log：`research/evidence/_tvactl_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false, source `local_npz_cache_force_fetch_false`.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, and dir-sign-run stay held with no PR. This seal does not reopen them. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Late-share was not opened.  
ZERO_FAMILY_EXHAUSTED does not upgrade claimable.  
Seal SHA：`77f7e22e0675077dfaa4044b8eec990e55890659`. The following commit records this SHA. Local seal finished 2026-12-12 16:10 HKT. Runner next family tick-volume-abs-change-late-share-htf was not started.
