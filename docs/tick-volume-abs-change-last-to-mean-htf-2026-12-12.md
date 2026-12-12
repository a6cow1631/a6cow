# tick-volume-abs-change-last-to-mean-htf — Track 1 TVACLTM

整理時間：2026-12-12 15:53（香港時間 UTC+8）  
Worker：cloud screen · Exness M5  
Branch：`cursor/tick-volume-abs-change-last-to-mean-htf-3a4a`  
Screen commit：`b3c4b0463c21af644a262f9f4edb98f885d205fa`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud ZERO_FAMILY_EXHAUSTED is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1140 TVACL4：local seal ZERO_FAMILY_EXHAUSTED 0／24；accepted head `2299441038979c7e733f8c10a11f5566c357d459`
- Seal SHA `0a68ada2f8b5200f8b7750d7f86124a91998f823`
- Merge-base of #1140 stayed `4c9a1238f157f136e1a7fc0959beb62eb7baadf2`
- This tip merge-base equals the #1140 head. Git base equals that head.
- GitHub stack：attach above #1140.
- #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Turn-density was not opened. It stays a closed rename of sealed #1133.
- Held tips stay held, including #1128, #1117, #1107, #1104, #1096, and #1094.
- Size-skew, kurtosis, and other higher-moment families stay closed.

## 機制
- Live series：sign(window close displacement) × last look-window absolute tick-volume change divided by the window mean of those absolute changes.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Ratio is `|Δtv[i]| / mean(|Δtv|)` inside the look window.
- Sealed #1139 is the last absolute change minus the window median, divided by abs(median)+1. Sealed #1140 is the lag-4 Pearson.
- Level is the rolling mean of that last-to-mean ratio. Floor 1.00. Wave32 EURUSD H1 median ≈0.9989. XAUUSD H1 median ≈1.0014.
- `compute_tvacltm_z_level` matches the probe series. Generated level maxdiff 0 on EURUSD H1.
- Rolling level is not nearly constant. EURUSD median ≈0.9989, std ≈0.2371, IQR ≈0.2693, near-median share ≈0.041. XAUUSD median ≈1.0014, std ≈0.2358, IQR ≈0.2796, near-median share ≈0.044.
- H1 Spearman versus sealed #1140 ≈−0.053 / 0.006. Versus sealed #1139 ≈0.772 / 0.806. Versus sealed change-size rank ≈0.835 / 0.847. All below the 0.995 rescale gate.
- Not a monotonic rescale, not a near-perfect inverse, and not a near complement of the sealed series checked.
- Modes：TvacltmFail／TvacltmClear／TvacltmBoth

## 成績
Cloud screen. Not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=73 e_is=−0.1570；Clear n_is=32 e_is=−0.0103；Both n_is=74 e_is=−0.1705。XAUUSD H1 Fail n_is=80 e_is=−0.1075；Clear n_is=32 e_is=+0.1813；Both n_is=83 e_is=+0.0387。XAUUSD Both clears n_is≥50 and e_is>0. XAUUSD Clear e_is>0 but n_is=32, below the escalate count. |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_TVACLTMHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘 | proxy ≈**0.0577%/日** `XAGUSD-TVACLTMHTF-H1-TvacltmClear-L24-M2-R48-TS48` n_is=17 e_is=+0.1706 e_oos=+0.6177 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-peak-lag-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_last_to_mean_htf_2026_12_12/`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, and nonzero-diff run stay held with no PR. This screen does not reopen them. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Peak-lag was not opened.  
ZERO_FAMILY_EXHAUSTED does not upgrade claimable.  
Screen SHA：`b3c4b0463c21af644a262f9f4edb98f885d205fa`. The following commit records this SHA. Cloud screen finished 2026-12-12 15:53 HKT. Runner next family tick-volume-abs-change-peak-lag-htf was not started.
