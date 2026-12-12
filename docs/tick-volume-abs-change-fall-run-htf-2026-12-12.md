# tick-volume-abs-change-fall-run-htf — Track 1 TVACFR

整理時間：2026-12-12 14:40（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-fall-run-htf-3a4a`  
Open tip：recorded by the following commit  
Screen commit：`d30e514064ae053815277069f0864532ea838205`  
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
- Level is the rolling mean of that abs-change-fall-run. Floor 0.12. EURUSD H1 median ≈0.1181. XAUUSD H1 median ≈0.1181.
- `compute_tvacfr_z_level` builds `prev = abs(tv[j−1]−tv[j−2])` and `cur = abs(tv[j]−tv[j−1])` and extends the run when `cur < prev`. The strategy calls that series at line 578.
- Rolling level is not nearly constant. EURUSD std ≈0.0280, IQR ≈0.0382, near-median share ≈0.338. XAUUSD std ≈0.0280, IQR ≈0.0399, near-median share ≈0.326.
- H1 Spearman versus sealed #1130 ≈−0.5428 on EURUSD and ≈−0.5710 on XAUUSD. Pair inversion ≈69.4% and ≈71.2%.
- Versus sealed #1131 ≈0.0201 and ≈−0.0562. Pair inversion ≈49.2% and ≈52.0%.
- Versus sealed #1125 ≈0.3902 and ≈0.2713. Pair inversion ≈36.2% and ≈40.3%.
- Versus sealed #1127 ≈−0.0028 and ≈0.0295. Pair inversion ≈50.1% and ≈49.1%.
- Versus #1124 ≈−0.1405 and ≈−0.1431. Versus size memory ≈0.2894 and ≈0.2215. Versus change-sign persist ≈0.0594 and ≈0.0177.
- Not a monotonic rescale and not a near-perfect inverse. Screen proceeds.
- Modes：TvacfrFail／TvacfrClear／TvacfrBoth

## 成績
Cloud screen. Not a seal.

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
cloud run log：`research/evidence/_tvacfr_prescreen_run.log`
