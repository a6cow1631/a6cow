# tick-volume-abs-change-median-gap-htf — Track 1 TVACMG

整理時間：2026-12-12 15:42（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-median-gap-htf-3a4a`  
Open tip：`39461f58fe09d1eeb0de045ea704755ca5df1af8`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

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
- Level is the rolling mean of that median gap. Floor 0.39. Local EURUSD H1 median ≈0.3905. Local XAUUSD H1 median ≈0.4435.
- `compute_tvacmg_z_level` takes the last absolute change, subtracts the window median, and divides by abs(median)+1. The strategy calls that series at line 563. Generated level matches the probe series, maxdiff 0 on both books.
- Local rolling level is not nearly constant. EURUSD median ≈0.3905, std ≈0.8194, IQR ≈0.5677, near-median share ≈0.022. XAUUSD median ≈0.4435, std ≈0.6709, IQR ≈0.6038, near-median share ≈0.019. Neither book meets the nearly-constant hold.
- Local H1 Spearman versus sealed #1138 ≈0.4612 on EURUSD and ≈0.3759 on XAUUSD. Versus sealed change-size rank ≈0.6950 and ≈0.7251. Versus relative size ≈0.0182 and ≈−0.0379. Versus #1137 ≈0.1395 and ≈−0.0522.
- Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series. Screen proceeds.
- Modes：TvacmgFail／TvacmgClear／TvacmgBoth

## 成績
Cloud screen. Not the local seal.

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
run log：`research/evidence/_tvacmg_prescreen_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, and nonzero-diff run stay held with no PR. This screen does not reopen them. #1128 stays held. Size-skew was not opened. Turn-density was not opened.  
Screen commit：`39461f58fe09d1eeb0de045ea704755ca5df1af8`. The following commit records this SHA. PRESCREEN_FAIL does not upgrade claimable.
