# tick-volume-abs-change-lag2-memory-htf — Track 1 TVACL2

整理時間：2026-12-12 15:12（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-lag2-memory-htf-3a4a`  
Open tip：recorded by the following commit  
Screen commit：`ad9417991f9e552515ca841f61ab4caf4095fd25`  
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
- Level is the rolling mean of that lag-2 memory. Floor 0.49. EURUSD H1 median ≈0.4928. XAUUSD H1 median ≈0.5439.
- `compute_tvacl2_z_level` correlates `|Δtv|` with the value two steps earlier. The strategy calls that series at line 576.
- Rolling level is not nearly constant. EURUSD std ≈0.0753, IQR ≈0.1065, near-median share ≈0.104. XAUUSD std ≈0.0729, IQR ≈0.1007, near-median share ≈0.110.
- H1 Spearman versus sealed #1135 ≈0.0957 on EURUSD and ≈0.1418 on XAUUSD. Pair inversion ≈46.6% and ≈45.1%.
- Versus sealed #1133 ≈0.2506 and ≈0.2477. Pair inversion ≈41.5% and ≈41.6%.
- Versus sealed #1134 ≈0.3475 and ≈0.3026. Pair inversion ≈38.1% and ≈39.7%.
- Versus sealed #1130 ≈−0.0512 and ≈0.0150. Versus #1131 ≈0.0378 and ≈0.1283. Versus #1132 ≈0.0783 and ≈−0.0407.
- Versus sealed change-size memory ≈0.3472 and ≈0.2556. Pair inversion ≈38.2% and ≈41.4%. Versus held stay-share ≈−0.2506 and ≈−0.2480.
- Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series. Screen proceeds.
- Modes：Tvacl2Fail／Tvacl2Clear／Tvacl2Both

## 成績
Cloud screen. Not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVACL2HTF_PRESCREEN_FAIL` |
| 最佳非過閘 | 六格 e_is≤0。Runner proxy **0.0**。XAUUSD H1 Clear n_is=25，e_is=−0.0967，e_oos=−0.4314，未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-lag1-memory-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_lag2_memory_htf_2026_12_12/`  
cloud run log：`research/evidence/_tvacl2_prescreen_run.log`
