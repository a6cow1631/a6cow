# quote-close-step-half-window-centroid-bin-agree-proxy-shock-htf — Track 2 Q2HQ

整理時間：2026-12-12 17:45（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hq-quote-close-step-half-window-centroid-bin-agree-proxy-shock-htf-a730`  
Open tip：handed for the local desk seal.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local rerun on DESKTOP-PKSLKH3 is the seal.

## 上游
- #1160 QCSHWBA：PRESCREEN_FAIL 0／6；full 24 not opened；seal `8c059839db31457364ec8b7328d0ec0b673c8420`
- Best nonpass ≈0.1607%/day not admitted.
- Accepted head `e022bcba9398e0a62f3f16651696370efd6a9804`.
- This tip merge-base equals that accepted head.
- #1160 stays sealed. Do not replace #1160.
- #1158 stays sealed. Accepted #1158 head `d904b39b0b89fd4138c6298d1a20a4ebd4274339`.
- #1156 stays sealed.
- #1152 stays sealed.
- #1104 head `a3c21dc25f791e8cfe578abafa28146e1768374f` is not an ancestor. #1104 stays held unsealed.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- #1128 modal share stays held. Tip `1797b2b1760632bd636d627d14479ff2514034ac` is not an ancestor.

## 機制
- Live series：inside WIN=24, form the 23 close-to-close steps. Split them into the first 11 and the last 12.
- Demean each part and take the real FFT.
- Compute the power-weighted centroid of the non-DC bins. Round that centroid to the nearest integer bin. A centroid exactly halfway rounds upward.
- The live series is 1 when both parts have positive non-DC power and the same rounded centroid bin, and 0 otherwise.
- A zero-variance part scores 0. Windows need fully finite closes.
- `compute_qcshwcba_z_level` calls `quote_close_step_half_window_centroid_bin_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint：period-4 sine = 1, period-6 sine = 1, period-8 sine = 1, period-12 sine = 1, period-2 alternation = 0, straight line = 0, static parabola = 1, two equal tones = 1, zero-variance = 0.
- Not the sealed close-step half-window dominant-bin agreement. On a period-8 window the rounded centroids are both 2 while the dominant bins are both 1. On the mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)`, this series scores 1 and #1160 scores 0.
- Not the sealed close half-window agreement. Period-2 and a straight line score 0 here and 1 on #1158.
- Not the sealed dominant harmonic share. Two equal tones score 1 here and 0.5 on #1152.
- Not the sealed dominant-bin location. Period-6 scores 1 here and 2/3 on #1156.
- Modes：QcshwcbaFail／QcshwcbaClear／QcshwcbaBoth
- Geometry assert：GEOM_OK. Early = 0.7500, late ≈0.2333, std ≈0.4989. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs.

## Geometry vs neighbors
Local recheck on the live series. Standing neighbor gate holds a class only when mean abs versus a sealed screen is below 0.20. The geometry path clears that gate.

Early closes follow a period-8 sine, amplitude 0.020. Late closes follow the hash clock, seed 3, scale 0.008. Nearest sealed peer is #1152 harmonic share, mean abs ≈0.3468, corr ≈0.4906. Change-size persistence mean abs ≈0.3540. Versus #1160 close-step half-window agreement, mean abs ≈0.4315, corr ≈0.1444. Versus #1158 half-window agreement, mean abs ≈0.4492. Versus #1156 dominant-bin location, mean abs ≈0.5089. 89 compared screens. No compared screen has mean abs below 0.20.

Local Wave32 H1 rolling-level hold did not fire. EURUSD n=8272 std ≈0.0775, IQR ≈0.0833, near-median ≈0.1333. XAUUSD n=8269 std ≈0.0827, IQR ≈0.0972, near-median ≈0.1071.

Cloud prescreen did not run. `wave23_er_push_v1` and `wave33_is_stable_v1` are absent. Public bars were not downloaded. No prescreen hit count is reported.
