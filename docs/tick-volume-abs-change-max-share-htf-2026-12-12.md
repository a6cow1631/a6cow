# tick-volume-abs-change-max-share-htf — Track 1 TVACMS

整理時間：2026-12-12 15:39（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-max-share-htf-3a4a`  
Open tip：`744133580ddadc60098c8612be66c3445777ec8b`  
Screen commit：`3d02dec0fd0d11de5b66eef37528abe7e5281278`  
Seal SHA：`3463e5f1b1ce8a7d7c1904ed319f2fb58b5535fd`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1137 TVACL3：local seal ZERO_FAMILY_EXHAUSTED 0／24；local prescreen 2／6；accepted head `c19416715cea0651d0571b76dbc65135e690011c`
- Seal SHA `75878d326e04f1fced9e04ebe2f52fab617def9b`
- Best nonpass ≈0.0652%/day on `GBPUSD-TVACL3HTF-H1-Tvacl3Fail-L24-M2-R48-TS48`, n_is=97, e_is=−0.2622, e_oos=+0.2009, not admitted.
- Merge-base equals that #1137 head. Git base equals that head.
- GitHub stack：attach above #1137. Accepted only after the merge-base check.
- #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Held tips stay held, including stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, #1128, #1117, and #1107.
- Size-skew, kurtosis, and other higher-moment families stay closed.

## Held before this screen
All checks used sealed wave32 H1.

- abs-change lag-1 memory held. Spearman versus sealed lag-1 change-size memory is 1.0. No PR.
- abs-change last-rank held. Spearman versus sealed change-size rank is 1.0. No PR.
- abs-change size dispersion held. Spearman versus sealed change-size dispersion is 1.0. No PR.
- abs-change size gini held. Spearman versus sealed change-size gini is 1.0. No PR.
- abs-change above-median share held. Nearly constant. Spearman versus sealed above-median share is 1.0. No PR.
- abs-change relative size held. Spearman versus sealed relative size is 1.0. No PR.
- abs-change expand share held. Spearman versus sealed #1130 rise-share is 1.0. No PR.

## 機制
- Live series：sign(window close displacement) × largest look-window absolute tick-volume change divided by the sum of those absolute changes.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Max share is `max(|Δtv|) / sum(|Δtv|)`.
- Sealed change-size gini and dispersion use the same absolute-change series. They are not this ratio.
- Level is the rolling mean of that max share. Floor 0.16. Local EURUSD H1 median ≈0.1613. Local XAUUSD H1 median ≈0.1610.
- `compute_tvacms_z_level` takes the largest absolute change over the look window, divides by the window sum, and the strategy calls that series at line 564.
- Local rolling level is not nearly constant. EURUSD n=8297, median ≈0.1613, std ≈0.0549, IQR ≈0.0681, near-median share ≈0.178. XAUUSD n=8294, median ≈0.1610, std ≈0.0429, IQR ≈0.0523, near-median share ≈0.196. Neither book meets the nearly-constant hold.
- Local H1 Spearman versus sealed change-size dispersion ≈0.9496 on EURUSD and ≈0.9382 on XAUUSD. Pair inversion ≈9.8% and ≈11.1%. Versus 1 minus that dispersion ≈−0.9496 and ≈−0.9382.
- Versus sealed change-size gini ≈0.8505 and ≈0.8455. Pair inversion ≈17.2% and ≈17.8%. Versus 1 minus that gini ≈−0.8505 and ≈−0.8455.
- Versus sealed volume gini ≈0.6887 and ≈0.5061. Versus #1137 ≈0.2048 and ≈0.0019. Versus #1136 ≈0.2634 and ≈0.1051. Versus #1135 ≈0.0788 and ≈0.0629. Versus #1133 ≈0.0032 and ≈−0.0865. Versus #1130 ≈−0.0606 and ≈0.0052.
- Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series. Local seal proceeds.
- Modes：TvacmsFail／TvacmsClear／TvacmsBoth

## 成績
Local rerun. Cloud PRESCREEN_FAIL is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=129 e_is=−0.1654；Clear n_is=36 e_is=−0.1989；Both n_is=137 e_is=−0.1214。XAUUSD H1 Fail n_is=102 e_is=−0.0947；Clear n_is=25 e_is=−0.3957；Both n_is=105 e_is=−0.1926。All six cells e_is≤0. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVACMSHTF_PRESCREEN_FAIL` |
| 最佳非過閘 | proxy ≈**0.0566%/日** `XAUUSD-TVACMSHTF-H1-TvacmsClear-L24-M2-R48-TS48` n_is=25 e_is=−0.3957 e_oos=+0.6449 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-median-gap-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_max_share_htf_2026_12_12/`  
local run log：`research/evidence/_tvacms_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, and nonzero-diff run stay held with no PR. This seal does not reopen them. #1128 stays held. Size-skew was not opened. Median-gap was not opened.  
PRESCREEN_FAIL does not upgrade claimable.  
Seal SHA：`3463e5f1b1ce8a7d7c1904ed319f2fb58b5535fd`. The following commit records this SHA. Local seal finished 2026-12-12 15:39 HKT. Runner next family tick-volume-abs-change-median-gap-htf was not started.
