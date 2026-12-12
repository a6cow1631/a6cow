# tick-volume-abs-change-turn-share-htf — Track 1 TVACTS

整理時間：2026-12-12 14:48（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-turn-share-htf-3a4a`  
Open tip：recorded by the following commit  
Screen commit：`66a06d90249646fa1354e834777198041cf3f617`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud ZERO_FAMILY_EXHAUSTED is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1132 TVACFR：local seal PRESCREEN_FAIL 0／6；accepted head `c36fdce5094f2abe82d877454577020e52f55510`
- Seal SHA `5a1d4293a227497384e095c6a2b8662083a8a873`
- Merge-base equals that #1132 head. Git base equals that head.
- GitHub stack：attach above #1132. Accepted only after the merge-base check.
- #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- #1132 stays sealed. Held tips stay held, including abs-change fall share, #1128, #1117, and #1107.

## Skipped before this screen
Abs flat-pair rate ≈0.001199 on EURUSD and ≈0.000120 on XAUUSD.

- abs-change flat-share held. Rolling level nearly constant. Median 0, IQR 0, near-median share ≈0.959 / 0.996.
- abs-change flat-run held. Median 0, IQR 0, near-median share ≈0.959 / 0.996.
- abs-change nonzero-diff share held. Median 1, IQR 0, near-median share ≈0.959 / 0.996. Nearly the complement of held flat-share.
- abs-change nonzero-diff run held. Median ≈0.9167, IQR 0, near-median share ≈0.953 / 0.995.

## 機制
- Live series：sign(window close displacement) × fraction of comparable direction pairs where the absolute tick-volume change reverses rise or fall.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. A turn is a rise of `|Δtv|` followed by a fall, or a fall followed by a rise. Unchanged absolute changes are skipped.
- This is not sealed #1130 rise share, #1131 rise run, or #1132 fall run. This is not a volume-level turn share.
- Level is the rolling mean of that abs-change-turn-share. Floor 0.64. EURUSD H1 median ≈0.6448. XAUUSD H1 median ≈0.6548.
- `compute_tvacts_z_level` counts a turn when the current absolute-change direction differs from the previous nonzero direction. The strategy calls that series at line 585.
- Rolling level is not nearly constant. EURUSD std ≈0.0736, IQR ≈0.1012, near-median share ≈0.120. XAUUSD std ≈0.0705, IQR ≈0.0933, near-median share ≈0.115.
- H1 Spearman versus sealed #1130 ≈0.0954 on EURUSD and ≈0.1141 on XAUUSD. Pair inversion ≈46.9% and ≈46.2%.
- Versus sealed #1131 ≈−0.4603 and ≈−0.4188. Pair inversion ≈66.6% and ≈64.9%.
- Versus sealed #1132 ≈−0.5275 and ≈−0.5918. Pair inversion ≈69.1% and ≈71.8%.
- Versus sealed #1125 ≈−0.3777 and ≈−0.3310. Versus #1127 ≈−0.0227 and ≈−0.0755. Versus size memory ≈−0.3387 and ≈−0.3472. Versus held fall share ≈−0.0950 and ≈−0.1127. Versus change-sign persist ≈−0.0698 and ≈0.0399.
- Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series. Screen proceeds.
- Modes：TvactsFail／TvactsClear／TvactsBoth

## 成績
Cloud screen. Not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → escalate full 24 |
| 預篩 hit | XAUUSD H1 Fail n_is=119 e_is=+0.0371，但 is_ratio=0.170 未過閘 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_TVACTSHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘日率代理 | ≈**0.0957%/日**（XAUUSD H1 TvactsFail，n_is=119，e_is=+0.0371，e_oos=+0.2182；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-turn-run-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_turn_share_htf_2026_12_12/`  
cloud run log：`research/evidence/_tvacts_prescreen_run.log`
