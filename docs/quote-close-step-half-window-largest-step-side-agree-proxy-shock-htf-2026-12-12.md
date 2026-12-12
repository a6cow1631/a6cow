# quote-close-step-half-window-largest-step-side-agree-proxy-shock-htf — Track 2 Q2HT

整理時間：2026-12-12 18:40（香港時間 UTC+8）  
Worker：cloud screen host. Local seal stays on DESKTOP-PKSLKH3 · Exness M5.  
Branch：`cursor/q2ht-quote-close-step-half-window-largest-step-side-agree-proxy-shock-htf-a730`  
Open tip：handed for the local desk seal.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local rerun on DESKTOP-PKSLKH3 is the seal.

## 上游
- #1169 QCSHWUCA：local seal `THICK_EDGE_QCSHWUCAHTF_ZERO_FAMILY_EXHAUSTED` 0/24 after local prescreen 3/6；seal `7ba8b5672534aa902a55e95f144088d26ce3aaea`
- Accepted head `c0bd090e676af593bd69c388787bd19a3ca97a51`.
- This tip merge-base equals that accepted head.
- #1169 stays sealed. Do not replace #1169. Do not reopen up-count agreement.
- #1166 stays sealed.
- #1162 stays sealed.
- #1160 stays sealed.
- #1158 stays sealed.
- #1156 stays sealed.
- #1152 stays sealed.
- #1104 head `a3c21dc25f791e8cfe578abafa28146e1768374f` is not an ancestor. #1104 stays held unsealed.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- #1128 modal share stays held. Tip `1797b2b1760632bd636d627d14479ff2514034ac` is not an ancestor.
- Run-length agreement and sign-run stay held. They are not this tip.
- Half-window displacement-sign agreement stays unopened.

## 機制
- Live series：inside WIN=24, form the 23 close-to-close steps. Split them into the first 11 and the last 12.
- In each half, take the first index of the largest absolute step. A step whose absolute size is within 1e-12 of that half's maximum is the same size, so the first of those indices wins.
- A half whose largest absolute step is 0 has no peak. The live series is 0 when either half has no peak.
- Otherwise a half is late when its peak index is at least floor(half-size/2): first half late at index 5 or later, last half late at index 6 or later.
- The live series is 1 when both halves are late or both are early, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwlssa_z_level` calls `quote_close_step_half_window_largest_step_side_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 1 peaks 0/0, period-6 sine = 1 peaks 0/0, period-8 sine = 1 peaks 0/0, period-12 sine = 1 peaks 0/0, period-2 alternation = 1 peaks 0/0, straight line = 1 peaks 0/0, static parabola = 0 peaks 0/11, two equal tones = 1 peaks 0/0, zero-variance = 0 no peak. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 0, peaks 9/0.
- The scores match the local level-check scores. Not sealed #1169：the sines, period-2, a straight line, and two equal tones score 1 here and 0 on #1169. A flat window scores 0 here and 1 on #1169.
- Not sealed #1166：period-2 scores 1 here and 0 on #1166. A static parabola and a flat window score 0 here and 1 on #1166. The mixed window scores 0 here and 1 on #1166.
- Modes：QcshwlssaFail／QcshwlssaClear／QcshwlssaBoth
- Geometry assert：GEOM_OK. Early = 1.0000, late ≈0.2917, std ≈0.4862. Early closes follow a period-6 sine, amplitude 0.020. Late closes follow the bins clock, bins 2 through 5. The inherited #1169 hash close clock does not clear this series：late ≈0.4167. Geometry is not a daily rate and is not the seal. The wait-note early mean used bare argmax. The handed series uses the level-check tie rule, and that series is the one that cleared the desk level check.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs.

## Geometry vs neighbors
- Versus sealed #1152 harmonic share, mean abs ≈0.2291, Spearman ≈0.6750, inversion ≈0.1150.
- Versus sealed #1169 up-count agreement, mean abs ≈0.5381.
- Versus sealed #1166 sign-change agreement, mean abs ≈0.4036.
- Versus sealed #1162 centroid-bin agreement, mean abs ≈0.2614.
- Versus sealed #1160 close-step half-window bin agreement, mean abs ≈0.2538.
- Versus sealed #1158 close half-window agreement, mean abs ≈0.3147.
- Versus sealed #1156 dominant-bin location, mean abs ≈0.4772.
- 92 compared screens. No compared screen has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99.

## Local level
- Local Wave32 H1 rolling-level hold did not fire. EURUSD n=8272 std ≈0.0658, IQR ≈0.0712, near-median ≈0.1501. XAUUSD n=8269 std ≈0.0658, IQR ≈0.0573, near-median ≈0.2080.
- Level note, owned by another worker：`internal/quote-step-close-step-half-window-largest-step-side-agree-local-level-2026-12-12.md`.

## Cloud screen
- Standing prescreen is EURUSD+XAUUSD H1.
- The runner imports `a6research.wave23_er_push_v1`, and that module is absent. `wave33_is_stable_v1` is also absent. No wave32 M5 npz cache is present. Public bars were not downloaded.
- No prescreen hit count. Full 24 was not opened.
- Cloud screen is not the seal.

Do not merge. #1169 stays sealed. #1128 and pop stay held. Run-length and sign-run stay held. No second class.
