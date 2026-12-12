# tick-volume-abs-change-turn-share-htf — Track 1 TVACTS

整理時間：2026-12-12 14:47（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-turn-share-htf-3a4a`  
Open tip：`0cc0c61e92a81e5cfd34829fd8c1d11323116cc1`  
Screen commit：`66a06d90249646fa1354e834777198041cf3f617`  
Seal SHA：`6d8130711097658f6794feefee0b96c08861e552`  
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
- Level is the rolling mean of that abs-change-turn-share. Floor 0.64. Local EURUSD H1 median ≈0.6448. Local XAUUSD H1 median ≈0.6548.
- `compute_tvacts_z_level` counts a turn when the current absolute-change direction differs from the previous nonzero direction. Unchanged absolute changes reset the pair. The strategy calls that series at line 585.
- Local rolling level is not nearly constant. EURUSD n=8297, median ≈0.6448, std ≈0.0736, IQR ≈0.1012, near-median share ≈0.120. XAUUSD n=8294, median ≈0.6548, std ≈0.0705, IQR ≈0.0933, near-median share ≈0.115. Neither book meets the nearly-constant hold.
- Local H1 Spearman versus sealed #1130 ≈0.0945 on EURUSD and ≈0.1175 on XAUUSD. Pair inversion ≈47.3% and ≈46.1%.
- Versus 1 minus the sealed #1130 level ≈−0.0944 and ≈−0.1174.
- Versus sealed #1131 ≈−0.4636 and ≈−0.4170. Pair inversion ≈66.4% and ≈64.5%.
- Versus sealed #1132 ≈−0.5273 and ≈−0.5970. Pair inversion ≈68.9% and ≈72.6%.
- Versus sealed #1125 ≈−0.3764 and ≈−0.3347. Versus #1127 ≈−0.0238 and ≈−0.0731.
- Versus held fall share ≈−0.0941 and ≈−0.1158. Versus held flat share ≈−0.0259 and ≈−0.0666. Versus held nonzero-diff share ≈0.0259 and ≈0.0666.
- Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series. Local seal proceeds.
- Modes：TvactsFail／TvactsClear／TvactsBoth

## 成績
Local rerun. Cloud ZERO_FAMILY_EXHAUSTED is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → escalate full 24 |
| 預篩 | EURUSD H1 Fail n_is=128 e_is=−0.2019；Clear n_is=40 e_is=−0.2261；Both n_is=133 e_is=−0.1928。XAUUSD H1 Fail n_is=119 e_is=+0.0371；Clear n_is=31 e_is=−0.3177；Both n_is=126 e_is=−0.1120。 |
| 預篩 hit | XAUUSD H1 Fail n_is=119 e_is=+0.0371，但 is_ratio=0.170 未過閘 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_TVACTSHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘日率代理 | ≈**0.0957%/日**（XAUUSD H1 TvactsFail，n_is=119，e_is=+0.0371，e_oos=+0.2182；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-turn-run-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_turn_share_htf_2026_12_12/`  
local run log：`research/evidence/_tvacts_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false.  
Held abs-change fall share, flat-share, flat-run, nonzero-diff share, and nonzero-diff run stay held with no PR. This seal does not reopen them. #1128 stays held.  
Seal SHA：`6d8130711097658f6794feefee0b96c08861e552`. The following commit records this SHA. Local seal finished 2026-12-12 14:47 HKT. Runner next family tick-volume-abs-change-turn-run-htf was not started.
