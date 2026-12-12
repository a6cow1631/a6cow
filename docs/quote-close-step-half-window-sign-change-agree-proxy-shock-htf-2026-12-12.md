# quote-close-step-half-window-sign-change-agree-proxy-shock-htf — Track 2 Q2HR

整理時間：2026-12-12 18:01（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hr-quote-close-step-half-window-sign-change-agree-proxy-shock-htf-a730`  
Open tip：handed for the local desk seal.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local rerun on DESKTOP-PKSLKH3 is the seal.

## 上游
- #1162 QCSHWCBA：PRESCREEN_FAIL 0／6；full 24 not opened；seal `50bb6de8bc41a17d6a53bf1785d367953b31c88c`
- Best nonpass ≈0.1161%/day not admitted.
- Accepted head `84b41e6d2a8b96ce16965e6d23d16db08125c06a`.
- This tip merge-base equals that accepted head.
- #1162 stays sealed. Do not replace #1162.
- #1160 stays sealed. Accepted #1160 head `e022bcba9398e0a62f3f16651696370efd6a9804`.
- #1158 stays sealed.
- #1156 stays sealed.
- #1152 stays sealed.
- #1104 head `a3c21dc25f791e8cfe578abafa28146e1768374f` is not an ancestor. #1104 stays held unsealed.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- #1128 modal share stays held. Tip `1797b2b1760632bd636d627d14479ff2514034ac` is not an ancestor.
- Pop stays held.

## 機制
- Live series：inside WIN=24, form the 23 close-to-close steps. Split them into the first 11 and the last 12.
- Drop exact-zero steps on each part. Count sign changes among the remaining steps. A part with fewer than two remaining steps contributes count 0.
- The live series is 1 when the two parts have the same sign-change count, and 0 otherwise.
- Windows need fully finite closes.
- `compute_qcshwsca_z_level` calls `quote_close_step_half_window_sign_change_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint：period-4 sine = 1, period-6 sine = 1, period-8 sine = 1, period-12 sine = 1, period-2 alternation = 0, straight line = 1, static parabola = 1, two equal tones = 1, zero-variance = 1.
- Period-2 scores 0 because the first 11 steps change sign 10 times and the last 12 change sign 11 times.
- Not the sealed close-step half-window centroid-bin agreement. A straight line and a flat window score 1 here and 0 on #1162.
- Not the sealed close-step half-window dominant-bin agreement. A straight line and a flat window score 1 here and 0 on #1160. On the mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)`, this series scores 1 and #1160 scores 0.
- Not the sealed close half-window agreement. Period-2 scores 0 here and 1 on #1158. A flat window scores 1 here and 0 on #1158.
- Not the sealed dominant harmonic share. Two equal tones score 1 here and 0.5 on #1152. Period-2 scores 0 here and 1 on #1152.
- Not the sealed dominant-bin location. The mixed window location is 2/3. Period-6 scores 1 here.
- Modes：QcshwscaFail／QcshwscaClear／QcshwscaBoth
- Geometry assert：GEOM_OK. Early = 0.6000, late ≈0.2333, std ≈0.4874. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs.

## Geometry vs neighbors
Early closes follow a period-6 sine, amplitude 0.020. Late closes follow the hash clock, seed 3, scale 0.008. Nearest sealed peer is #1162 centroid-bin agreement, mean abs ≈0.3756, corr ≈0.2963. Versus #1160 mean abs ≈0.4569. Versus #1158 mean abs ≈0.4365. Versus #1152 mean abs ≈0.4156. Versus #1156 mean abs ≈0.4941. Versus change-size reversal share mean abs ≈0.5699. 90 compared screens. No compared screen has mean abs below 0.20.

A period-12 hash clock with seed 3 also clears, early = 0.8375, nearest #1162 mean abs ≈0.2589. The wider-margin period-6 path is the geometry path.

Local Wave32 H1 rolling-level hold did not fire. EURUSD n=8272, std ≈0.1086, IQR ≈0.1597, near-median ≈0.0633. XAUUSD n=8269, std ≈0.1008, IQR ≈0.1458, near-median ≈0.0715.

## Local screen
Cloud prescreen did not run and is not the seal. `wave23_er_push_v1` and `wave33_is_stable_v1` are absent on this checkout. No wave32 M5 cache is present. Public bars were not downloaded. No prescreen hit count is reported. Full 24 was not opened.

Runner next family, not opened：`next-class-chosen-at-seal`. No second class. #1162 stays sealed. #1128 stays held. Pop stays held.
