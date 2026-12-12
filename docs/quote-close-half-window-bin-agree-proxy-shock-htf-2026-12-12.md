# quote-close-half-window-bin-agree-proxy-shock-htf — Track 2 Q2HO

整理時間：2026-12-12 17:22（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2ho-quote-close-half-window-bin-agree-proxy-shock-htf-a730`  
Open tip：records the seal SHA below  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local rerun on DESKTOP-PKSLKH3 is the seal.

## 上游
- #1156 QCDBL：ZERO_FAMILY_EXHAUSTED 0／24；prescreen 3／6；full 24 ran；seal `1a1149ccc1253067898d60b5f7a16123755d2182`
- Best nonpass ≈0.1292%/day not admitted.
- Accepted head `df2e6c04e60d4c0e3f3e495eeb808ff10eefb083`.
- This tip merge-base equals that accepted head. Git base equals that head.
- GitHub stack：attached above #1156, position 4 of 4. Stack object number 1153. Stack object base is the #1106 seal `7c4caff10ec627c5ca4ef162e19d45e5b5d2c1b1`.
- #1156 stays sealed. Do not replace #1156.
- #1152 stays sealed. Seal `f1018a9f7a2863ae8dbec807f456747431a68308`. Accepted #1152 head `4308788b503725fec99d361e54ea0ca6ef24dda5`.
- #1104 head `a3c21dc25f791e8cfe578abafa28146e1768374f` is not an ancestor. #1104 stays held unsealed.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- #1128 modal share stays held. Tip `1797b2b1760632bd636d627d14479ff2514034ac` is not an ancestor.
- #1117, #1107, #1096, and #1094 are also not ancestors.

## 機制
- Live series：inside WIN=24, split the closes into the first 12 and the last 12.
- Demean each half and take the real FFT.
- The live series is 1 when both halves share the same non-DC dominant bin, and 0 otherwise.
- A power within `1e-9` relative of the half maximum is a tie. Ties take the lowest non-DC bin.
- A zero-variance half scores 0. Windows need fully finite closes.
- `compute_qchwba_z_level` calls `quote_close_half_window_bin_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on the sealed series：period-6 sine = 1, period-12 sine = 1, period-2 alternation = 1, straight line = 1, static parabola = 1, two equal tones at period 6 and period 12 = 1, zero-variance = 0.
- Not the sealed dominant harmonic share. Two-tone agreement is 1 while harmonic share is 0.5.
- Not the sealed dominant-bin location. Period-2 agreement is 1 while dominant-bin location is 0.
- Modes：QchwbaFail／QchwbaClear／QchwbaBoth
- Geometry assert：GEOM_OK. Early = 1.0000, late ≈0.2917, std ≈0.4874. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs.

## Geometry vs neighbors
Local recheck on the sealed series. Standing neighbor gate holds a class only when mean abs versus a sealed screen is below 0.20. The geometry path clears that gate.

| Peer | mean abs | corr |
|---|---|---|
| QCDHS #1152 close-path dominant harmonic share | ≈0.2221 | ≈0.7295 |
| QCDBL #1156 close-path dominant-bin location | ≈0.3092 | ≈0.5448 |
| change-size persistence | ≈0.3321 | ≈0.6763 |
| QBCT body-center travel | ≈0.3355 | ≈0.6819 |
| close-path tortuosity | ≈0.3782 | ≈0.5287 |

Nearest sealed peer on this geometry path: #1152 harmonic share, mean abs ≈0.2221. Mean abs stays at or above 0.20. 87 compared screens. Geometry hold hits 0.

Geometry closes: early period-12 sine, amplitude 0.020; late hash, seed 17, scale 0.008. The inherited #1156 white path is not used.

Local Spearman / sampled pair inversion versus the two sealed spectral screens, seed 1158. The rescale hold fires only at Spearman ≥0.995 or pair inversion ≤0.01. Standing inverse is |Spearman| ≥0.995. Neither fired.
- Geometry versus #1152 harmonic share ≈0.7101 / 0.0985. Complement Spearman ≈−0.7103.
- Geometry versus #1156 dominant-bin location ≈0.5341 / 0.1680. Complement Spearman ≈−0.5341.
- EURUSD H1 versus #1152 ≈0.1409 / 0.4186. Versus #1156 ≈−0.0412 / 0.5546.
- XAUUSD H1 versus #1152 ≈0.1272 / 0.4247. Versus #1156 ≈−0.0379 / 0.5623.
- Complements stayed inside the same gates. Spearman stayed below 0.995 and above −0.995. Pair inversion stayed above 0.01 and below 0.99.

Sealed Wave32 H1 books, same live series, descriptive neighbor figures. Nearest mean abs stays at or above 0.20. EURUSD nearest ≈0.3841. XAUUSD nearest ≈0.3947. Those live-book figures are not the geometry gate that handed the class. Geometry hold hits stay 0.

## Rolling level
Local recheck on the strategy level from the named sealed books, H1 resample min_children=4. The hold did not fire.
- EURUSD H1：n=8272, median ≈0.4427, std ≈0.1082, IQR ≈0.1198, near-median share ≈0.0988. Not nearly constant.
- XAUUSD H1：n=8269, median ≈0.4462, std ≈0.1017, IQR ≈0.1094, near-median share ≈0.1057. Not nearly constant.
- Prior desk check used the same series and did not fire. Strategy-level std, IQR, and near-median share match that check.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.
- Raw series, not the hold gate：EURUSD median = 1, std ≈0.4863, IQR = 1, near-median ≈0.616. XAUUSD median = 1, std ≈0.4888, IQR = 1, near-median ≈0.605.

## 成績
Local rerun. Cloud screen did not run and is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=186 e_is=−0.2413；Clear n_is=17 e_is=+0.1219；Both n_is=192 e_is=−0.2076。XAUUSD H1 Fail n_is=201 e_is=+0.0730 e_oos=−0.1052；Clear n_is=31 e_is=−0.4991；Both n_is=207 e_is=+0.0589 e_oos=+0.1178。EURUSD Clear has e_is>0 but n_is=17, below 50. XAUUSD Fail and XAUUSD Both have n_is≥50 and e_is>0. Neither passes IS-stable. |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_QCHWBAHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘 | proxy ≈**0.0655%/日** `XAUUSD-QCHWBAHTF-H1-QchwbaBoth-L24-M2-R48-TS48` n_is=207 e_is=+0.0589 e_oos=+0.1178 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `next-class-chosen-at-seal`（本席未開） |

Full 24 passers 0. Best nonpass fails IS≪OOS, is_ratio=0.500<0.6.

## Evidence
`research/evidence/thick_edge_quote_close_half_window_bin_agree_proxy_shock_htf_2026_12_12/`  
local run log：`research/evidence/_qchwba_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false, source `local_npz_cache_force_fetch_false`. Sealed books `EURUSD_M5_6c37ad6319af.npz` and `XAUUSD_M5_d9213a8896ae.npz`. Runner evidence rows point at that sealed cache through the local junction, sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12` and `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`.  
#1128, #1104, and #1101 stay out of ancestry. #1128 stays held. No second Track 2 mechanism was opened.  
ZERO_FAMILY_EXHAUSTED does not upgrade claimable.  
Local seal finished 2026-12-12 17:22 HKT.
Seal commit：`8e2cb504542a595502d9828c37ef32eb1c7cb531`. The following commit records this SHA. The seal commit is not moved.
