# quote-close-dominant-bin-location-proxy-shock-htf — Track 2 Q2HN

整理時間：2026-12-12 17:10（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hn-quote-close-dominant-bin-location-proxy-shock-htf-a730`  
Open tip：records the seal SHA below  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Missing cloud screen is not the seal. Geometry is not a daily rate. Local rerun on DESKTOP-PKSLKH3 is the seal.

## 上游
- #1152 QCDHS：ZERO_FAMILY_EXHAUSTED 0／24；prescreen 1／6；full 24 ran；seal `f1018a9f7a2863ae8dbec807f456747431a68308`
- Best nonpass ≈0.0712%/day not admitted.
- Accepted head `4308788b503725fec99d361e54ea0ca6ef24dda5`.
- This tip merge-base equals that accepted head. Git base equals that head.
- GitHub stack：attached above #1152, position 3 of 3. Stack object number 1153. Stack object base is the #1106 seal `7c4caff10ec627c5ca4ef162e19d45e5b5d2c1b1`.
- #1152 stays sealed. Do not replace #1152.
- #1104 head `a3c21dc25f791e8cfe578abafa28146e1768374f` is not an ancestor. #1104 stays held unsealed.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- #1128 modal share stays held. Tip `1797b2b1760632bd636d627d14479ff2514034ac` is not an ancestor.
- #1117, #1107, #1096, and #1094 are also not ancestors.
- #1155 local seal stays accepted as `THICK_EDGE_TVAC9HTF_PRESCREEN_FAIL` 0/6, seal `103101a19c14b41a25707246718d482701e2d893`, pushed head `e6d0b589c413a5678516c90d2642f94ea3733fb7`. That seal was not reopened.

## 機制
- Live series：inside WIN=24, demean the closes and take the real FFT.
- The live series is `1 − k/12`, where `k` is the non-DC bin with the largest power.
- Ties take the lowest non-DC bin. A zero-variance window scores 0. Windows need fully finite closes.
- `compute_qcdbl_z_level` calls `quote_close_dominant_bin_location_series`. The strategy calls that level.
- Identity reprint：period-6 sine = 2/3, period-12 sine = 5/6, period-2 alternation = 0, straight line ≈0.9167, static parabola ≈0.9167, zero-variance = 0.
- Not the sealed dominant harmonic share. Period-2 scores 0 here and 1 on harmonic share.
- Not a higher-order fit residual ratio. Not a cubic or later polynomial residual. Not a quadratic-coefficient bow. Not a residual-from-line share. Not a linear residual-to-span ratio. Not a run length. Not a reversal delay. Not a post-high share. Not adjacent-window size expansion.
- Modes：QcdblFail／QcdblClear／QcdblBoth
- Geometry assert：GEOM_OK. Early = 0.7500, late ≈0.2708, std ≈0.2796. Geometry is not a daily rate and is not the seal.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs.

## Geometry vs neighbors
Local geometry recheck on this tip. Standing neighbor gate holds a class only when mean abs versus a sealed screen is below 0.20. The geometry path clears that gate.

| Peer | mean abs | corr |
|---|---|---|
| QCDHS #1152 close-path dominant harmonic share | ≈0.2331 | ≈0.7240 |
| open-touch entropy | ≈0.2379 | n/a |
| absolute-return volume rank gap | ≈0.2383 | ≈−0.0734 |
| change-size rise share | ≈0.2417 | ≈0.3623 |
| range-change volume share | ≈0.2426 | ≈−0.0331 |
| QBCT body-center travel | ≈0.4654 | ≈0.6874 |

Nearest sealed peer on this geometry path: #1152 harmonic share, mean abs ≈0.2331. Mean abs stays at or above 0.20. Local compared screens 86. Cloud handoff printed 96. Geometry hold hits 0.

Geometry closes: early period-8 sine, amplitude 0.020; late white noise, seed 17, scale 0.012. The inherited #1152 hash path fails this series on the late gate and is not used.

Sealed Wave32 H1 books, same live series, descriptive neighbor figures. On those live books, nearest mean abs versus the copied quote screens is below 0.20, with corr near zero. Those live-book mean abs figures are not the geometry gate that cleared and handed the class. The standing neighbor gate rechecked for this seal is the geometry-path mean abs gate.

## Rolling level
Local Wave32 H1 rolling-level hold did not fire. Rechecked on the strategy level from the named sealed books, H1 resample min_children=4.
- EURUSD H1：n=8272, median ≈0.0299, std ≈0.0255, IQR ≈0.0341, near-median share ≈0.324. Not nearly constant.
- XAUUSD H1：n=8269, median ≈0.0292, std ≈0.0262, IQR ≈0.0311, near-median share ≈0.343. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.
- Raw series, not the hold gate: EURUSD median ≈0.9167, std ≈0.0600, IQR = 0, near-median ≈0.803. XAUUSD median ≈0.9167, std ≈0.0602, IQR = 0, near-median ≈0.804. Raw IQR is 0 because the median window sits on k=1. The rolling-level gate does not use that raw IQR.
- Prior desk check used the same series and did not fire. Strategy-level std, IQR, and near-median share match that check.

## 成績
Local rerun. Missing cloud screen is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **3／6** → 開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=160 e_is=−0.2395；Clear n_is=75 e_is=−0.3663；Both n_is=190 e_is=−0.1968。XAUUSD H1 Fail n_is=168 e_is=+0.0768 e_oos=+0.1393；Clear n_is=77 e_is=+0.1209 e_oos=+0.0794；Both n_is=197 e_is=+0.0848 e_oos=+0.2210。 Three cells have n_is≥50 and e_is>0. |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_QCDBLHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘 | proxy ≈**0.1292%/日** `XAUUSD-QCDBLHTF-H1-QcdblBoth-L24-M2-R48-TS48` n_is=197 e_is=+0.0848 e_oos=+0.2210 未過 admission（IS≪OOS is_ratio=0.384<0.6） |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `next-class-chosen-at-seal`（本席未開） |

Admitted prescreen cells do not pass IS-stable. Full 24 passers 0.

## Evidence
`research/evidence/thick_edge_quote_close_dominant_bin_location_proxy_shock_htf_2026_12_12/`  
local run log：`research/evidence/_qcdbl_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false, source `local_npz_cache_force_fetch_false`. Sealed books `EURUSD_M5_6c37ad6319af.npz` and `XAUUSD_M5_d9213a8896ae.npz`. Runner evidence rows point at that sealed cache through the local junction, sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12` and `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`.  
#1128, #1104, and #1101 stay out of ancestry. #1128 stays held. No second Track 2 mechanism was opened.  
ZERO_FAMILY_EXHAUSTED does not upgrade claimable.  
Local seal finished 2026-12-12 17:10 HKT.
Seal commit：`1a1149ccc1253067898d60b5f7a16123755d2182`. The following commit records this SHA. The seal commit is not moved.
