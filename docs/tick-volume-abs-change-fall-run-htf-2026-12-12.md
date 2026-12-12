# tick-volume-abs-change-fall-run-htf — Track 1 TVACFR

整理時間：2026-12-12 14:38（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-fall-run-htf-3a4a`  
Open tip：`017f71bf6d66fba3dc171510aef4bcec90217e1a`  
Screen commit：`d30e514064ae053815277069f0864532ea838205`  
Seal SHA：`5a1d4293a227497384e095c6a2b8662083a8a873`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1131 TVACRR：local seal PRESCREEN_FAIL 0／6；accepted head `d30deab2afc715e0052451ebc86b57092fa4c45a`
- Seal SHA `0d5cd1953d41c1fa95ddc0adeb30d651a0603f03`
- Merge-base equals that #1131 head. Git base equals that head.
- GitHub stack：attach above #1131. Accepted only after the merge-base check.
- #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- #1131 stays sealed. #1128, #1117, and #1107 stay held unsealed.
- Abs-change fall share was held with no PR. It is nearly the complement of sealed #1130 on XAUUSD. Abs flat-pair rate ≈0.00120 on EURUSD and ≈0.00012 on XAUUSD.

## 機制
- Live series：sign(window close displacement) × longest consecutive fall of the absolute tick-volume change, divided by look length.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. An absolute-change fall is `|Δtv[j]| < |Δtv[j−1]|`. This is not sealed #1131, which counts a longest rise of the absolute change. This is not the held abs-change fall share. This is not sealed #1124, which counts a longest fall of the signed change series.
- Level is the rolling mean of that abs-change-fall-run. Floor 0.12. Local EURUSD H1 median ≈0.1181. Local XAUUSD H1 median ≈0.1181.
- `compute_tvacfr_z_level` builds `prev = abs(tv[j−1]−tv[j−2])` and `cur = abs(tv[j]−tv[j−1])` and extends the run when `cur < prev`. The strategy calls that series at line 578.
- Local rolling level is not nearly constant. EURUSD n=8297, median ≈0.1181, std ≈0.0280, IQR ≈0.0382, near-median share ≈0.338. XAUUSD n=8294, median ≈0.1181, std ≈0.0279, IQR ≈0.0399, near-median share ≈0.327. Neither book meets the nearly-constant hold.
- Local H1 Spearman versus sealed #1130 ≈−0.5406 on EURUSD and ≈−0.5670 on XAUUSD. Pair inversion ≈69.3% and ≈71.2%.
- Versus 1 minus the sealed #1130 level ≈0.5406 and ≈0.5669. Pair inversion ≈30.7% and ≈28.8%. This run is not a near-perfect complement of sealed #1130.
- Versus sealed #1131 ≈0.0242 and ≈−0.0487. Pair inversion ≈48.9% and ≈51.9%.
- Versus sealed #1124 signed change-fall-run ≈−0.1438 and ≈−0.1304. Pair inversion ≈55.2% and ≈55.1%.
- Versus sealed #1125 ≈0.3893 and ≈0.2713. Pair inversion ≈36.1% and ≈39.8%.
- Versus sealed #1127 ≈−0.0022 and ≈0.0248. Pair inversion ≈49.6% and ≈49.3%.
- Not a monotonic rescale and not a near-perfect inverse. Screen proceeds.
- Modes：TvacfrFail／TvacfrClear／TvacfrBoth

## 成績
Local rerun. Cloud PRESCREEN_FAIL 0/6 is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=95 e_is=−0.1822；Clear n_is=33 e_is=−0.0691；Both n_is=102 e_is=−0.1022。XAUUSD H1 Fail n_is=95 e_is=−0.1122；Clear n_is=28 e_is=−0.0355；Both n_is=101 e_is=−0.1251。All six cells have e_is≤0. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVACFRHTF_PRESCREEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.1025%/日**（XAUUSD H1 TvacfrFail，n_is=95，e_is=−0.1122，e_oos=+0.4076；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-flat-share-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_fall_run_htf_2026_12_12/`  
local run log：`research/evidence/_tvacfr_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false.  
Abs-change fall share stays held with no PR. This seal does not reopen it. #1128 stays held.  
Seal SHA：`5a1d4293a227497384e095c6a2b8662083a8a873`. The following commit records this SHA. Local seal finished 2026-12-12 14:38 HKT. Runner next family tick-volume-abs-change-flat-share-htf was not started.
