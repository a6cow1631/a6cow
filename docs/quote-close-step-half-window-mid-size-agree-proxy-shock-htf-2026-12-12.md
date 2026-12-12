# quote-close-step-half-window-mid-size-agree-proxy-shock-htf — Track 2 Q2HY

整理時間：2026-12-12 19:52（香港時間 UTC+8）  
Worker：cloud handoff for local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hy-quote-close-step-half-window-mid-size-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. The local desk runs the screen and the seal.  
No hit count. Full 24 was not opened. Do not merge.

## 上游
- #1183 QCSHWTA：local seal `THICK_EDGE_QCSHWTAHTF_PRQCSHWTASEEN_FAIL` 0/6. Full 24 stayed closed. Seal `b93f2cd4f052fbc6fa0c3ab817b254d86f6b9490`
- Accepted head `650cb106acb2b4f90e9c6059588d4ee427a2a156`.
- This tip merge-base equals that accepted head.
- #1183 stays sealed. Do not replace #1183. Do not reopen tercile agreement.
- #1180 stays sealed. Do not reopen absolute last-step size agreement.
- #1176 stays sealed. Do not reopen last-step size-change agreement.
- #1173 stays sealed.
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
- Quarter displacement, first-size, and early-size stay unopened.
- Pop stays held.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half has 11 absolute close steps. The middle consecutive pair of a half is absolute step index 5 and absolute step index 6. For the first half those steps are `abs(close[6] - close[5])` and `abs(close[7] - close[6])`. For the last half those steps are `abs(close[18] - close[17])` and `abs(close[19] - close[18])`.
- A pair with no size-change sign, including a pair whose two absolute steps are equal within 1e-12, scores that half as 0 and the window as 0. Otherwise the half scores 1 when the later absolute step grew and -1 when it shrank. The live series is 1 when both halves have the same grow or shrink sign, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwmsa_z_level` calls `quote_close_step_half_window_mid_size_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 0, period-6 sine = 0, period-8 sine = 0, period-12 sine = 0, period-2 alternation = 0, straight line = 0, static parabola = 0, two equal tones = 0, zero-variance = 0. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 1.
- Not held last-step sign agreement：period-4, period-12, period-2, a straight line, and two equal tones score 0 here and 1 on that held series. Not sealed #1183：period-4, period-6, period-12, period-2, and two equal tones score 0 here and 1 on #1183. Not sealed #1180：period-4, period-8, period-12, period-2, a straight line, and two equal tones score 0 here and 1 on #1180. Not sealed #1176：period-6 and period-12 score 0 here and 1 on the sealed #1176 module. The mixed window scores 1 on both this series and sealed #1176.
- Modes：QcshwmsaFail／QcshwmsaClear／QcshwmsaBoth
- Geometry assert：GEOM_OK. Early = 0.6625, late ≈0.3333, std ≈0.4997. Early closes follow a period-12 sine, amplitude 0.020. Late closes follow the bins clock, bins 2 through 5. White seed 3 late ≈0.5333 and white seed 17 late = 0.55, both on that early path, fail the late gate. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs. A monotonic rescale is held when |Spearman| ≥ 0.995, or pair inversion ≤ 0.01 or ≥ 0.99.

## Geometry vs neighbors
- Versus sealed #1171 largest-step side agreement, mean abs ≈0.3122, Spearman ≈0.3951, inversion ≈0.1462.
- Versus sealed #1180 absolute last-step size agreement, mean abs ≈0.3782, Spearman ≈0.2431, inversion ≈0.2703.
- Versus sealed #1166 sign-change agreement, mean abs ≈0.3807, Spearman ≈0.2433, inversion ≈0.2687.
- Versus sealed #1152 harmonic share, mean abs ≈0.3825, Spearman ≈0.3206, inversion ≈0.2846.
- Versus sealed #1183 tercile agreement, mean abs ≈0.3832, Spearman ≈0.2921, inversion ≈0.1838.
- Versus sealed #1173 displacement-sign agreement, mean abs ≈0.4213, Spearman ≈0.1734, inversion ≈0.3245.
- Versus sealed #1158 close half-window agreement, mean abs ≈0.4670, Spearman ≈0.0751, inversion ≈0.4235.
- Versus sealed #1176 last-step size-change agreement, mean abs ≈0.5761, Spearman ≈-0.1540, inversion ≈0.6507.
- Versus held last-step sign agreement, mean abs ≈0.2538, Spearman ≈0.5196, inversion ≈0.0728. The inversion hold does not fire.
- 97 compared screens, including sealed #1183. No compared screen has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99. The largest absolute Spearman is ≈0.3951 versus largest-step side agreement. The inversion closest to a hold is ≈0.1462 versus largest-step side agreement. Both stay inside the hold cuts.
- The handed sealed #1183 series matches the sealed #1183 module on the geometry path, maxdiff 0, n=394. The handed sealed #1180 series matches the sealed #1180 module on the same path, maxdiff 0, n=394. The handed sealed #1176 series matches the sealed #1176 module on the same path, maxdiff 0, n=394.

## Screen
Cloud prescreen did not run and is not the seal. The runner imports `a6research.wave23_er_push_v1`, and that module is not in this checkout. `wave33_is_stable_v1` is also absent. No wave32 M5 npz cache is present. Public bars were not downloaded. No prescreen hit count is reported. Full 24 was not opened. This missing module is the same cloud limit as the earlier quote tips. It is not a prescreen fail and not a prescreen clear. The local desk runs the screen.

ENABLE=false. Claimable stays 0.2782. #1183 stays sealed. #1180 stays sealed. #1176 stays sealed. #1128 and pop stay held. Run-length and sign-run stay held. Last-step sign agreement stays held. No second class.

Do not merge.
