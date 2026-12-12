# tick-volume-abs-change-lag4-memory-htf — Track 1 TVACL4

整理時間：2026-12-12 15:50（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-lag4-memory-htf-3a4a`  
Open tip：`0bd480fe1e693f2fcfef3e82bd256190104701c7`  
Screen commit：`56b2c08ce902d11ee2e84ac5a2c742b8822b4159`  
Seal SHA：`0a68ada2f8b5200f8b7750d7f86124a91998f823`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud ZERO_FAMILY_EXHAUSTED is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1139 TVACMG：local seal PRESCREEN_FAIL 0／6；accepted head `4c9a1238f157f136e1a7fc0959beb62eb7baadf2`
- Seal SHA `cf94072a89b236a5611a6b47239b27bd2dfc8e3e`
- Merge-base of #1139 stayed `bbb75f4b19c5ef0cc252cfc9ebc2a65d6e0b375e`
- This tip merge-base equals the #1139 head. Git base equals that head.
- GitHub stack：attach above #1139. Accepted only after the merge-base check.
- #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Turn-density was not opened. XAUUSD H1 Spearman versus sealed #1133 turn-share ≈0.99935, inversion ≈0.00135, a rescale of that sealed turn family. EURUSD Spearman versus #1133 ≈0.9932.
- Held tips stay held, including stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, #1128, #1117, and #1107.
- Size-skew, kurtosis, and other higher-moment families stay closed.

## 機制
- Live series：sign(window close displacement) × lag-4 Pearson of look-window absolute tick-volume changes, mapped to `(corr+1)/2`.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Memory is the Pearson of `|Δtv[j]|` with `|Δtv[j−4]|`.
- Sealed #1137 is lag-3. Sealed #1136 is lag-2. Sealed change-size memory is lag-1.
- Level is the rolling mean of that lag-4 memory. Floor 0.49. Local EURUSD H1 median ≈0.4888. Local XAUUSD H1 median ≈0.4398.
- `compute_tvacl4_z_level` correlates `arr[:-4]` with `arr[4:]` and maps the correlation to (corr+1)/2. The strategy calls that series at line 579.
- Local rolling level is not nearly constant. EURUSD n=8297, median ≈0.4888, std ≈0.0710, IQR ≈0.0954, near-median share ≈0.102. XAUUSD n=8294, median ≈0.4398, std ≈0.0761, IQR ≈0.1036, near-median share ≈0.101. Neither book meets the nearly-constant hold.
- Local H1 Spearman versus sealed #1139 ≈−0.0390 on EURUSD and ≈0.0181 on XAUUSD. Pair inversion ≈51.0% and ≈50.1%. Versus 1 minus #1139 ≈0.0390 and ≈−0.0181.
- Versus sealed #1138 ≈0.0005 and ≈0.0721. Versus sealed #1137 ≈0.0652 and ≈0.2239. Pair inversion versus #1137 ≈47.6% and ≈42.2%. Versus sealed #1136 ≈−0.1506 and ≈−0.2292. Versus sealed #1133 ≈0.0564 and ≈−0.1162. Versus sealed change-size memory ≈−0.1065 and ≈−0.1658.
- Turn-density has no module on this tip. It stays closed. Held turn-density Spearman from the closed-family check is not this seal's gate.
- Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series. Local seal proceeds.
- Modes：Tvacl4Fail／Tvacl4Clear／Tvacl4Both

## 成績
Local rerun. Cloud ZERO_FAMILY_EXHAUSTED is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=113 e_is=−0.1713；Clear n_is=34 e_is=−0.5662；Both n_is=121 e_is=−0.2862。XAUUSD H1 Fail n_is=71 e_is=+0.2642；Clear n_is=19 e_is=−0.0841；Both n_is=74 e_is=+0.3236。XAUUSD Fail and Both clear n_is≥50 and e_is>0. |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_TVACL4HTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘 | proxy ≈**0.0872%/日** `EURUSD-TVACL4HTF-H1-Tvacl4Fail-L24-M2-R48-TS48` n_is=113 e_is=−0.1713 e_oos=+0.2335 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-last-to-mean-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_lag4_memory_htf_2026_12_12/`  
local run log：`research/evidence/_tvacl4_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false.  
Held stay-share, lag-1 memory, last-rank, size dispersion, size gini, above-median share, relative size, expand share, abs-change fall share, flat-share, flat-run, nonzero-diff share, and nonzero-diff run stay held with no PR. This seal does not reopen them. #1128 stays held. Size-skew was not opened. Turn-density was not opened. Last-to-mean was not opened.  
ZERO_FAMILY_EXHAUSTED does not upgrade claimable.  
Seal SHA：`0a68ada2f8b5200f8b7750d7f86124a91998f823`. The following commit records this SHA. Local seal finished 2026-12-12 15:50 HKT. Runner next family tick-volume-abs-change-last-to-mean-htf was not started.
