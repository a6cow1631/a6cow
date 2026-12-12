# quote-close-step-half-window-bin-agree-proxy-shock-htf — Track 2 Q2HP

整理時間：2026-12-12 17:35（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hp-quote-close-step-half-window-bin-agree-proxy-shock-htf-a730`  
Local seal：prescreen FAIL 0／6. Full 24 not opened.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local rerun on DESKTOP-PKSLKH3 is the seal.

## 上游
- #1158 QCHWBA：ZERO_FAMILY_EXHAUSTED 0／24；prescreen 2／6；full 24 ran；seal `8e2cb504542a595502d9828c37ef32eb1c7cb531`
- Best nonpass ≈0.0655%/day not admitted.
- Accepted head `d904b39b0b89fd4138c6298d1a20a4ebd4274339`.
- This tip merge-base equals that accepted head.
- #1158 stays sealed. Do not replace #1158.
- #1156 stays sealed. Accepted #1156 head `df2e6c04e60d4c0e3f3e495eeb808ff10eefb083`.
- #1152 stays sealed.
- #1159 stays sealed. Eleventh-diff was not reopened. Twelfth-diff was not opened.
- #1104 head `a3c21dc25f791e8cfe578abafa28146e1768374f` is not an ancestor. #1104 stays held unsealed.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- #1128 modal share stays held. Tip `1797b2b1760632bd636d627d14479ff2514034ac` is not an ancestor.
- GitHub stack：attached above #1158, position 5 of 5. Stack object number 1153. Stack object base is the #1106 seal `7c4caff10ec627c5ca4ef162e19d45e5b5d2c1b1`.

## 機制
- Live series：inside WIN=24, form the 23 close-to-close steps. Split them into the first 11 and the last 12.
- Demean each part and take the real FFT.
- The live series is 1 when both parts share the same non-DC dominant bin, and 0 otherwise.
- A power within `1e-9` relative of the part maximum is a tie. Ties take the lowest non-DC bin.
- A zero-variance part scores 0. Windows need fully finite closes.
- `compute_qcshwba_z_level` calls `quote_close_step_half_window_bin_agree_series`. The strategy calls that level. LOOK_H1=24.
- Handed series matches the accepted local level-check series, maxdiff 0 on EURUSD and on XAUUSD.
- Identity reprint：period-4 sine = 1, period-6 sine = 1, period-8 sine = 1, period-12 sine = 1, period-2 alternation = 0, straight line = 0, static parabola = 1, two equal tones = 1, zero-variance = 0.
- Not the sealed close half-window agreement. Period-2 and a straight line score 0 here and 1 on #1158.
- Not the sealed dominant harmonic share. Two equal tones score 1 here and 0.5 on #1152. Period-2 scores 0 here and 1 on #1152.
- Not the sealed dominant-bin location. Period-6 scores 1 here and 2/3 on #1156.
- Modes：QcshwbaFail／QcshwbaClear／QcshwbaBoth
- Geometry assert：GEOM_OK. Early = 0.7500, late ≈0.2333, std ≈0.4983. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs.

## Geometry vs neighbors
Local recheck on the live series. Standing neighbor gate holds a class only when mean abs versus a sealed screen is below 0.20. The geometry path clears that gate.

Early closes follow a period-8 sine, amplitude 0.020. Late closes follow the hash clock, seed 17, scale 0.008. Nearest sealed peer is change-size persistence, mean abs ≈0.3183, corr ≈0.4867. Versus #1152 harmonic share, mean abs ≈0.3304. Versus #1156 dominant-bin location, mean abs ≈0.3693. Versus #1158 half-window agreement, mean abs ≈0.3985, corr ≈0.2284. 117 compared screens. No compared screen has mean abs below 0.20.

## Rolling level
Local recheck on the sealed wave32 books. H1 resample, min_children=4. Strategy level matches the accepted rolling level, maxdiff 0. The hold did not fire.
- EURUSD H1：n=8272, median ≈0.2413, std ≈0.1273, IQR ≈0.1997, near-median share ≈0.0509. Not nearly constant.
- XAUUSD H1：n=8269, median ≈0.2517, std ≈0.1276, IQR ≈0.1944, near-median share ≈0.0544. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.

## 成績
Local rerun. Cloud screen did not run and is not this seal.

| 項 | 值 |
|---|---|
| Prescreen | EURUSD+XAUUSD H1, n_is≥50 and e_is>0 |
| Local prescreen | **0／6** |
| Full 24 | not opened |
| Status | `THICK_EDGE_QCSHWBAHTF_PRQCSHWBASEEN_FAIL` |
| Pass | **0／6** |
| Best nonpass | ≈**0.1607%/day** on `XAUUSD-QCSHWBAHTF-H1-QcshwbaFail-L24-M2-R48-TS48`, n_is=170, e_is=−0.0281, e_oos=+0.3196, not admitted |
| Claimable | **0.2782%/day** |
| ENABLE | false |

EURUSD H1 Fail n_is=185 e_is=−0.1009 e_oos=+0.0269；Clear n_is=73 e_is=−0.1462 e_oos=−0.7361；Both n_is=198 e_is=−0.0628 e_oos=−0.4113. XAUUSD H1 Fail n_is=170 e_is=−0.0281 e_oos=+0.3196；Clear n_is=74 e_is=−0.1509 e_oos=−0.4319；Both n_is=180 e_is=−0.0862 e_oos=+0.2818. No cell has n_is≥50 and e_is>0.

local run log：`research/evidence/_qcshwba_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false, source `local_npz_cache_force_fetch_false`. Sealed books `EURUSD_M5_6c37ad6319af.npz` and `XAUUSD_M5_d9213a8896ae.npz`. Runner evidence rows point at that sealed cache through the local junction, sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12` and `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`.  
Evidence：`research/evidence/thick_edge_quote_close_step_half_window_bin_agree_proxy_shock_htf_2026_12_12/`.  
#1158 stays sealed. #1156 stays sealed. #1152 stays sealed. #1128 stays held. Pop stays held. Twelfth-diff was not opened. Runner next_family `next-class-chosen-at-seal` was not opened.  
PRESCREEN_FAIL does not upgrade claimable.  
Local seal finished 2026-12-12 17:34 HKT.  
Seal commit：`8c059839db31457364ec8b7328d0ec0b673c8420`. The following commit records this SHA. The seal commit is not moved.
