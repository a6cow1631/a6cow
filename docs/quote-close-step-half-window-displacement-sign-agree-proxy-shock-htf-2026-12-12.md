# quote-close-step-half-window-displacement-sign-agree-proxy-shock-htf — Track 2 Q2HU

整理時間：2026-12-12 18:48（香港時間 UTC+8）  
Worker：cloud screen host. Local seal stays on DESKTOP-PKSLKH3 · Exness M5.  
Branch：`cursor/q2hu-quote-close-step-half-window-displacement-sign-agree-proxy-shock-htf-a730`  
Open tip：handed for the local desk seal.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local rerun on DESKTOP-PKSLKH3 is the seal.

## 上游
- #1171 QCSHWLSSA：local seal `THICK_EDGE_QCSHWLSSAHTF_ZERO_FAMILY_EXHAUSTED` 0/24 after local prescreen 2/6；seal `40c17d12d71e957ec41eda8b1705966dd630c306`
- Accepted head `a36bcfd4cbdf98094d1db85e4644fee11a014375`.
- This tip merge-base equals that accepted head.
- #1171 stays sealed. Do not replace #1171. Do not reopen largest-step side agreement.
- #1169 stays sealed.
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
- Half net step-sign agreement is a different series and stays unopened.

## 機制
- Live series：inside WIN=24, take the 24 closes. The first half is the first 12 closes. The last half is the last 12 closes.
- The first-half displacement is `close[11] − close[0]`. The last-half displacement is `close[23] − close[12]`, which skips the middle step.
- A half whose absolute displacement is at most 1e-12 has no sign. The live series is 0 when either half has no sign.
- Otherwise the live series is 1 when the two displacements have the same sign, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwdsa_z_level` calls `quote_close_step_half_window_displacement_sign_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 1, period-6 sine = 1, period-8 sine = 0, period-12 sine = 1, period-2 alternation = 1, straight line = 1, static parabola = 0, two equal tones = 1, zero-variance = 0. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 1.
- The scores match the local level-check scores. Not sealed #1171：period-8 scores 0 here and 1 on #1171. The mixed window scores 1 here and 0 on #1171.
- Not sealed #1169：the listed sines except period-8, period-2, a straight line, and two equal tones score 1 here and 0 on #1169. A flat window scores 0 here and 1 on #1169.
- Modes：QcshwdsaFail／QcshwdsaClear／QcshwdsaBoth
- Geometry assert：GEOM_OK. Early = 0.6625, late ≈0.3333, std ≈0.4998. Early closes follow a period-6 sine, amplitude 0.020. Late closes follow the bins clock, bins 2 through 5. Named hash and white clocks do not clear this series. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs.

## Geometry vs neighbors
- Versus sealed #1171 largest-step side agreement, mean abs ≈0.3655, Spearman ≈0.2841, inversion ≈0.2284.
- Versus sealed #1158 close half-window agreement, mean abs ≈0.3807.
- Versus sealed #1152 harmonic share, mean abs ≈0.3845.
- Versus sealed #1160 close-step half-window bin agreement, mean abs ≈0.4112.
- Versus sealed #1166 sign-change agreement, mean abs ≈0.4239.
- Versus sealed #1169 up-count agreement, mean abs ≈0.4721.
- Versus sealed #1162 centroid-bin agreement, mean abs ≈0.4746.
- Versus sealed #1156 dominant-bin location, mean abs ≈0.5161.
- 93 compared screens. No compared screen has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99.

## Local level
- Local Wave32 H1 rolling-level hold did not fire. EURUSD n=8272 std ≈0.0722, IQR ≈0.0729, near-median ≈0.1331. XAUUSD n=8269 std ≈0.0807, IQR ≈0.0764, near-median ≈0.1435.
- Level note, owned by another worker：`internal/quote-step-close-step-half-window-displacement-sign-agree-local-level-2026-12-12.md`.
- The synthetic preview std ≈0.011 and IQR 0 is not the desk gate. The local Wave32 rolling level decides, and that hold did not fire.

## Cloud screen
- Standing prescreen is EURUSD+XAUUSD H1.
- The runner imports `a6research.wave23_er_push_v1`, and that module is absent. `wave33_is_stable_v1` is also absent. No wave32 M5 npz cache is present. Public bars were not downloaded.
- No prescreen hit count. Full 24 was not opened.
- Cloud screen is not the seal.

Do not merge. #1171 stays sealed. #1128 and pop stay held. Run-length and sign-run stay held. No second class.
