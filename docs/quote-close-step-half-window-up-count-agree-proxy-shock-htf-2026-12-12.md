# quote-close-step-half-window-up-count-agree-proxy-shock-htf — Track 2 Q2HS

整理時間：2026-12-12 18:25（香港時間 UTC+8）  
Worker：cloud screen host. Local seal stays on DESKTOP-PKSLKH3 · Exness M5.  
Branch：`cursor/q2hs-quote-close-step-half-window-up-count-agree-proxy-shock-htf-a730`  
Open tip：handed for the local desk seal.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local rerun on DESKTOP-PKSLKH3 is the seal.

## 上游
- #1166 QCSHWSCA：local seal `THICK_EDGE_QCSHWSCAHTF_PASS_BELOW_0P61` 1/24；seal `052f6a87e90c0d07c7d4c2834158c503af3610bc`
- Accepted head `ace728e0bb5e87ee1bab2124db48fd8d4c3ff0cb`.
- This tip merge-base equals that accepted head.
- #1166 stays sealed. Do not replace #1166. Do not reopen sign-change agreement.
- #1162 stays sealed. Accepted #1162 head `84b41e6d2a8b96ce16965e6d23d16db08125c06a`.
- #1160 stays sealed.
- #1158 stays sealed.
- #1156 stays sealed.
- #1152 stays sealed.
- #1104 head `a3c21dc25f791e8cfe578abafa28146e1768374f` is not an ancestor. #1104 stays held unsealed.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- #1128 modal share stays held. Tip `1797b2b1760632bd636d627d14479ff2514034ac` is not an ancestor.
- Run-length agreement and sign-run stay held. They are not this tip.

## 機制
- Live series：inside WIN=24, form the 23 close-to-close steps. Split them into the first 11 and the last 12.
- Drop exact-zero steps on each part. Count the remaining steps that are strictly positive.
- A part with no remaining step contributes count 0.
- The live series is 1 when the two counts are equal, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwuca_z_level` calls `quote_close_step_half_window_up_count_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 0 counts 5/6, period-6 sine = 0 counts 3/4, period-8 sine = 0 counts 6/5, period-12 sine = 0 counts 5/6, period-2 alternation = 0 counts 5/6, straight line = 0 counts 11/12, static parabola = 0 counts 0/11, two equal tones = 0 counts 5/6, zero-variance = 1 counts 0/0. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 0, counts 5/6.
- The scores match the local level-check scores. The period-6 count on this identity window is 3 and 4, which is the wait-note count list. The series is not sealed #1166：the listed sines, a straight line, a static parabola, two equal tones, and the mixed window score 0 here and 1 on #1166. A flat window scores 1 on both. Period-2 scores 0 on both.
- Not sealed centroid-bin agreement：the sines score 0 here and 1 on #1162, and a flat window scores 1 here and 0 on #1162.
- Modes：QcshwucaFail／QcshwucaClear／QcshwucaBoth
- Geometry assert：GEOM_OK. Early = 0.6625, late ≈0.2917, std ≈0.4906. Early closes follow a period-6 sine, amplitude 0.010. Late closes follow the hash clock, seed 17, scale 0.008. The inherited #1166 close clock does not clear this series. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs.

## Geometry vs neighbors
- Versus sealed #1166 sign-change agreement, mean abs ≈0.3934.
- Versus sealed #1162 centroid-bin agreement, mean abs ≈0.4315.
- Wait-note neighbor scan on this path：nearest sealed peer #1160 mean abs ≈0.3604, Spearman ≈0.3182. 91 compared screens. No compared screen has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99.

## Local level
- Local Wave32 H1 rolling-level hold did not fire. EURUSD n=8272 std ≈0.0946, IQR ≈0.1319, near-median ≈0.0710. XAUUSD n=8269 std ≈0.1010, IQR ≈0.1493, near-median ≈0.0666.
- Level note, owned by another worker：`internal/quote-step-close-step-half-window-up-count-agree-local-level-2026-12-12.md`.

## Cloud screen
- Standing prescreen is EURUSD+XAUUSD H1.
- The runner imports `a6research.wave23_er_push_v1`, and that module is absent. `wave33_is_stable_v1` is also absent. No wave32 M5 npz cache is present. Public bars were not downloaded.
- No prescreen hit count. Full 24 was not opened.
- Cloud screen is not the seal.

Do not merge. #1166 stays sealed. #1128 and pop stay held. Run-length and sign-run stay held. No second class.
