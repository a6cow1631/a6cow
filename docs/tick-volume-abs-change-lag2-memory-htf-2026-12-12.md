# tick-volume-abs-change-lag2-memory-htf — Track 1 TVACL2

整理時間：2026-12-12 15:08（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-lag2-memory-htf-3a4a`  
Open tip：`75f620edab4528e7ee4ed2f4995d99a5f7fbe2c4`  
Screen commit：`ad9417991f9e552515ca841f61ab4caf4095fd25`  
Seal SHA：`94b8c495bf7493892283ee95b397c5c51a81d4bd`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1135 TVACSR：local seal PASS_BELOW 2／24；accepted head `747747802a59745eb8c4cae06a91ea3064cb0757`
- Seal SHA `fa1db651ffc2983d5851701837606cd939bcf4ed`
- Merge-base equals that #1135 head. Git base equals that head.
- GitHub stack：attach above #1135. Accepted only after the merge-base check.
- #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- #1135 stays sealed. Held tips stay held, including abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, stay-share, #1128, #1117, and #1107.

## Held before this screen
- abs-change stay-share held. Series: fraction of comparable direction pairs where the absolute tick-volume change keeps the same rise or fall.
- Rolling level is not nearly constant. EURUSD median ≈0.3552, std ≈0.0736, IQR ≈0.1012. XAUUSD median ≈0.3452, std ≈0.0705, IQR ≈0.0933.
- Near-perfect inverse and near complement of sealed #1133. EURUSD Spearman versus #1133 ≈−0.99994, pair inversion ≈99.98%, Spearman versus 1−#1133 ≈0.99994, inversion ≈0.00020. XAUUSD Spearman versus #1133 ≈−0.99992, inversion ≈99.98%, Spearman versus 1−#1133 ≈0.99992, inversion ≈0.00021. No PR.

## 機制
- Live series：sign(window close displacement) × lag-2 Pearson of look-window absolute tick-volume changes, mapped to (corr+1)/2.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Memory is Pearson of `|Δtv[j]|` with `|Δtv[j−2]|`.
- Sealed change-size memory is the lag-1 Pearson of those same absolute changes. This series uses lag 2.
- This is not sealed #1135, #1133, or #1134.
- Level is the rolling mean of that lag-2 memory. Floor 0.49. Local EURUSD H1 median ≈0.4928. Local XAUUSD H1 median ≈0.5441.
- `compute_tvacl2_z_level` correlates `|Δtv|` with the value two steps earlier, then maps the Pearson correlation to (corr+1)/2. The strategy calls that series at line 576.
- Local rolling level is not nearly constant. EURUSD n=8297, median ≈0.4928, std ≈0.0752, IQR ≈0.1063, near-median share ≈0.104. XAUUSD n=8294, median ≈0.5441, std ≈0.0732, IQR ≈0.1015, near-median share ≈0.107. Neither book meets the nearly-constant hold.
- Local H1 Spearman versus sealed #1135 ≈0.0959 on EURUSD and ≈0.1365 on XAUUSD. Pair inversion ≈46.2% and ≈46.3%.
- Versus sealed #1133 ≈0.2510 and ≈0.2517. Pair inversion ≈41.2% and ≈40.8%. Versus 1 minus the #1133 level ≈−0.2510 and ≈−0.2517.
- Versus sealed #1134 ≈0.3477 and ≈0.3000. Pair inversion ≈37.5% and ≈39.7%.
- Versus sealed #1130 ≈−0.0521 and ≈0.0072. Versus #1131 ≈0.0353 and ≈0.1286. Versus #1132 ≈0.0811 and ≈−0.0420.
- Versus sealed change-size memory ≈0.3469 and ≈0.2500. Pair inversion ≈38.1% and ≈41.2%. Versus 1 minus that memory ≈−0.3469 and ≈−0.2500.
- Held stay-share reconstructed on the same bars is the complement of sealed #1133. Versus that held stay-share ≈−0.2510 and ≈−0.2518. Versus 1 minus held stay-share ≈0.2510 and ≈0.2518.
- Versus held fall share ≈0.0494 and ≈−0.0085. Versus held flat share ≈0.0140 and ≈0.0350. Versus held nonzero-diff share ≈−0.0140 and ≈−0.0350.
- Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series. Local seal proceeds.
- Modes：Tvacl2Fail／Tvacl2Clear／Tvacl2Both

## 成績
Local rerun. Cloud PRESCREEN_FAIL is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=116 e_is=−0.4072；Clear n_is=36 e_is=−0.3227；Both n_is=122 e_is=−0.3438。XAUUSD H1 Fail n_is=151 e_is=−0.0099；Clear n_is=25 e_is=−0.0967；Both n_is=155 e_is=−0.0007。 |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVACL2HTF_PRESCREEN_FAIL` |
| 最佳非過閘 | 六格 e_is≤0。Runner proxy **0.0**。Least negative e_is is XAUUSD H1 Both n_is=155, e_is=−0.0007, e_oos=−0.1173. Cloud least-negative cell XAUUSD H1 Clear n_is=25, e_is=−0.0967, e_oos=−0.4314, not admitted |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-lag1-memory-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_lag2_memory_htf_2026_12_12/`  
local run log：`research/evidence/_tvacl2_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false.  
Held abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, and stay-share stay held with no PR. This seal does not reopen them. #1128 stays held.  
Seal SHA：`94b8c495bf7493892283ee95b397c5c51a81d4bd`. The following commit records this SHA. Local seal finished 2026-12-12 15:08 HKT. Runner next family tick-volume-abs-change-lag1-memory-htf was not started. PRESCREEN_FAIL does not upgrade claimable.
