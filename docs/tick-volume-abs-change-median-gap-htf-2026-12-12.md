# tick-volume-abs-change-median-gap-htf — Track 1 TVACMG

整理時間：2026-12-12 15:45（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-median-gap-htf-3a4a`  
Open tip：`6c0efe5ef9a94012745d8007328683e75439531a`  
Screen commit：`39461f58fe09d1eeb0de045ea704755ca5df1af8`  
Seal SHA：`cf94072a89b236a5611a6b47239b27bd2dfc8e3e`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1138 TVACMS：local seal PRESCREEN_FAIL 0／6；accepted head `bbb75f4b19c5ef0cc252cfc9ebc2a65d6e0b375e`
- Seal SHA `3463e5f1b1ce8a7d7c1904ed319f2fb58b5535fd`
- Merge-base of #1138 stayed `c19416715cea0651d0571b76dbc65135e690011c`
- This tip merge-base equals the #1138 head. Git base equals that head.
- GitHub stack：attach above #1138. Accepted only after the merge-base check.
- #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Held tips stay held, including stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, #1128, #1117, and #1107.
- Size-skew, kurtosis, and other higher-moment families stay closed.

## 機制
- Live series：sign(window close displacement) × last look-window absolute tick-volume change minus the window median, divided by abs(median)+1.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Median gap is `(|Δtv[last]| − median(|Δtv|)) / (|median(|Δtv|)| + 1)`.
- Sealed change-size rank and relative size use the same absolute-change series. They are not this gap.
- Level is the rolling mean of that median gap. Floor 0.39. Local EURUSD H1 median ≈0.3905. Local XAUUSD H1 median ≈0.4446.
- `compute_tvacmg_z_level` takes the last absolute change, subtracts the window median, and divides by abs(median)+1. The strategy calls that series at line 563.
- Local rolling level is not nearly constant. EURUSD n=8297, median ≈0.3905, std ≈0.8205, IQR ≈0.5707, near-median share ≈0.022. XAUUSD n=8294, median ≈0.4446, std ≈0.6696, IQR ≈0.6101, near-median share ≈0.020. Neither book meets the nearly-constant hold.
- Local H1 Spearman versus sealed #1138 ≈0.4615 on EURUSD and ≈0.3742 on XAUUSD. Pair inversion ≈33.7% and ≈36.6%. Versus 1 minus #1138 ≈−0.4615 and ≈−0.3742.
- Versus sealed change-size rank ≈0.6953 and ≈0.7256. Pair inversion ≈24.0% and ≈22.8%. Versus 1 minus that rank ≈−0.6953 and ≈−0.7255.
- Versus relative size ≈0.0220 and ≈−0.0299. Versus size dispersion ≈0.5412 and ≈0.4775. Versus size gini ≈0.5462 and ≈0.4925. Versus #1136 ≈0.2060 and ≈0.0557. Versus #1137 ≈0.1373 and ≈−0.0486.
- Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series. Local seal proceeds.
- Modes：TvacmgFail／TvacmgClear／TvacmgBoth

## 成績
Local rerun. Cloud PRESCREEN_FAIL is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=54 e_is=−0.0079；Clear n_is=17 e_is=−0.1045；Both n_is=54 e_is=−0.0079。XAUUSD H1 Fail n_is=67 e_is=−0.1551；Clear n_is=23 e_is=+0.5792；Both n_is=68 e_is=−0.0651。XAUUSD Clear has e_is>0 but n_is=23, below the escalate gate. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVACMGHTF_PRESCREEN_FAIL` |
| 最佳非過閘 | proxy ≈**0.0287%/日** `EURUSD-TVACMGHTF-H1-TvacmgFail-L24-M2-R48-TS48` n_is=54 e_is=−0.0079 e_oos=+0.2341 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-turn-density-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_median_gap_htf_2026_12_12/`  
local run log：`research/evidence/_tvacmg_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, and nonzero-diff run stay held with no PR. This seal does not reopen them. #1128 stays held. Size-skew was not opened. Turn-density was not opened.  
PRESCREEN_FAIL does not upgrade claimable.  
Seal SHA：`cf94072a89b236a5611a6b47239b27bd2dfc8e3e`. The following commit records this SHA. Local seal finished 2026-12-12 15:45 HKT. Runner next family tick-volume-abs-change-turn-density-htf was not started.
