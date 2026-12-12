# quote-close-step-half-window-last-step-size-agree-proxy-shock-htf — Track 2 Q2HV

整理時間：2026-12-12 19:08（香港時間 UTC+8）  
Worker：cloud screen host. Local seal stays on DESKTOP-PKSLKH3 · Exness M5.  
Branch：`cursor/q2hv-quote-close-step-half-window-last-step-size-agree-proxy-shock-htf-a730`  
Open tip：handed for the local desk seal.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local rerun on DESKTOP-PKSLKH3 is the seal.

## 上游
- #1173 QCSHWDSA：local seal `THICK_EDGE_QCSHWDSAHTF_ZERO_FAMILY_EXHAUSTED` 0/24 after local prescreen 2/6；seal `34d81514ba39901065baa05ad32a9028e2442c57`
- Accepted head `f42252e7ba388c7d089d030fd81c513c33bac3f1`.
- This tip merge-base equals that accepted head.
- #1173 stays sealed. Do not replace #1173. Do not reopen displacement-sign agreement.
- #1171 stays sealed.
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
- Last-step sign agreement stays held. The local IQR hold is the hold that fired. It is not this tip.

## 機制
- Live series：inside WIN=24, take the 24 closes. The first half is the first 12 closes. The last half is the last 12 closes.
- The first-half last size change compares `abs(close[11] − close[10])` with `abs(close[10] − close[9])`.
- The last-half last size change compares `abs(close[23] − close[22])` with `abs(close[22] − close[21])`.
- A half has no size-change sign when both absolute steps are at most 1e-12, or when the two absolute steps differ by at most 1e-12. The live series is 0 when either half has no size-change sign.
- Otherwise the live series is 1 when both halves grew, or both halves shrank, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwlsca_z_level` calls `quote_close_step_half_window_last_step_size_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 0, period-6 sine = 1, period-8 sine = 0, period-12 sine = 1, period-2 alternation = 0, straight line = 0, static parabola = 0, two equal tones = 1, zero-variance = 0. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 1.
- The scores match the local level-check scores. Not sealed #1173：period-4, period-2, and a straight line score 0 here and 1 on #1173. Not held last-step sign agreement：period-6 scores 1 here and 0 on that held series.
- Modes：QcshwlscaFail／QcshwlscaClear／QcshwlscaBoth
- Geometry assert：GEOM_OK. Early = 0.6625, late ≈0.3333, std ≈0.4996. Early closes follow a period-12 sine, amplitude 0.020. Late closes follow the bins clock, bins 2 through 5. Hash seed 17 and both white clocks on that early path fail the late gate. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs.

## Geometry vs neighbors
- Versus sealed #1162 centroid-bin agreement, mean abs ≈0.3782, Spearman ≈0.2634, inversion ≈0.2434.
- Versus sealed #1152 harmonic share, mean abs ≈0.3820.
- Versus sealed #1158 close half-window agreement, mean abs ≈0.3883.
- Versus sealed #1160 close-step half-window bin agreement, mean abs ≈0.3959.
- Versus sealed #1169 up-count agreement, mean abs ≈0.4188.
- Versus sealed #1173 displacement-sign agreement, mean abs ≈0.4289, Spearman ≈0.1590, inversion ≈0.3382.
- Versus sealed #1171 largest-step side agreement, mean abs ≈0.4416.
- Versus sealed change-size rise share, mean abs ≈0.4730, Spearman ≈0.3843.
- Versus sealed #1156 dominant-bin location, mean abs ≈0.4939.
- Versus sealed #1166 sign-change agreement, mean abs ≈0.5000.
- 94 compared screens. No compared screen has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99.

## Local level
- Local Wave32 H1 rolling-level hold did not fire. EURUSD n=8272 std ≈0.0250, IQR ≈0.0226, near-median ≈0.4665. XAUUSD n=8269 std ≈0.0222, IQR ≈0.0226, near-median ≈0.4589. Both IQRs sit just above 0.02.
- Level note, owned by another worker：`internal/quote-step-close-step-half-window-last-step-size-agree-local-level-2026-12-12.md`.
- The synthetic preview std ≈0.0104 and IQR 0 is not the desk gate. The local Wave32 rolling level decides, and that hold did not fire.
- Neighbor Spearman and inversion on the local rolling level stayed empty.

## Cloud screen
- Standing prescreen is EURUSD+XAUUSD H1.
- The runner imports `a6research.wave23_er_push_v1`, and that module is absent. `wave33_is_stable_v1` is also absent. No wave32 M5 npz cache is present. Public bars were not downloaded.
- No prescreen hit count. Full 24 was not opened.
- Cloud screen is not the seal.

Do not merge. #1173 stays sealed. #1128 and pop stay held. Run-length and sign-run stay held. Last-step sign agreement stays held. No second class.
