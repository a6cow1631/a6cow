# quote-close-step-half-window-absolute-last-step-size-agree-proxy-shock-htf — Track 2 Q2HW

整理時間：2026-12-12 19:35（香港時間 UTC+8）  
Worker：cloud handoff for local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hw-quote-close-step-half-window-absolute-last-step-size-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. The local desk runs the screen and the seal.  
No hit count. Full 24 was not opened. Do not merge.

## 上游
- #1176 QCSHWLSCA：local seal `THICK_EDGE_QCSHWLSCAHTF_PASS_BELOW_0P61` 2/24 after local prescreen 4/6；seal `8388f87c90a9afe62e984ca07de81254e8413c5d`
- Accepted head `56ca3d441cf402d46103a72e1b6c4a7d9a9f9c24`.
- This tip merge-base equals that accepted head.
- #1176 stays sealed. Do not replace #1176. Do not reopen last-step size-change agreement.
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
- Pop stays held.

## 機制
- Live series：inside WIN=24, take the 24 closes. The first-half last absolute step is `abs(close[11] − close[10])`. The last-half last absolute step is `abs(close[23] − close[22])`.
- If the larger of those two absolute steps is at most 1e-12, the live series is 0. Otherwise the live series is 1 when the two absolute steps differ by at most one quarter of the larger absolute step, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwalsa_z_level` calls `quote_close_step_half_window_absolute_last_step_size_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 1, period-6 sine = 0, period-8 sine = 1, period-12 sine = 1, period-2 alternation = 1, straight line = 1, static parabola = 0, two equal tones = 1, zero-variance = 0. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 1.
- The scores match the local level-check scores. Not held last-step sign agreement：period-8 scores 1 here and 0 on that held series. Not sealed #1176：period-4, period-8, period-2, and a straight line score 1 here and 0 on #1176.
- Modes：QcshwalsaFail／QcshwalsaClear／QcshwalsaBoth
- Geometry assert：GEOM_OK. Early = 0.6625, late = 0.25, std ≈0.4911. Early closes follow a period-6 sine, amplitude 0.020. Late closes follow white noise, seed 17, scale 0.012. Hash seed 3 and the bins clock on that early path fail the late gate. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs.

## Geometry vs neighbors
- Versus sealed #1158 close half-window agreement, mean abs ≈0.3579, Spearman ≈0.3174, inversion ≈0.1994.
- Versus sealed #1160 close-step half-window bin agreement, mean abs ≈0.3604.
- Versus sealed #1152 harmonic share, mean abs ≈0.3681.
- Versus sealed #1162 centroid-bin agreement, mean abs ≈0.3985.
- Versus sealed #1171 largest-step side agreement, mean abs ≈0.4086.
- Versus sealed #1156 dominant-bin location, mean abs ≈0.4387.
- Versus sealed #1169 up-count agreement, mean abs ≈0.4391.
- Versus sealed #1166 sign-change agreement, mean abs ≈0.4594.
- Versus sealed change-size rise share, mean abs ≈0.4987.
- Versus sealed #1176 last-step size-change agreement, mean abs ≈0.5685, Spearman ≈−0.1108, inversion ≈0.6121.
- Versus sealed #1173 displacement-sign agreement, mean abs ≈0.6041, Spearman ≈−0.1728, inversion ≈0.6728.
- Versus held last-step sign agreement, mean abs ≈0.2741, Spearman ≈0.5141, inversion ≈0.0605. The inversion hold does not fire.
- 95 compared screens in the wait note. No compared screen has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99.
- The handed sealed #1176 series matches the sealed #1176 module on the geometry path, maxdiff 0, n=394.

## Local level
Local Wave32 H1 rolling-level hold did not fire. Level note, owned by another worker: `internal/quote-step-close-step-half-window-absolute-last-step-size-agree-local-level-2026-12-12.md`.
- EURUSD H1：n=8272, median ≈0.2396, std ≈0.0798, IQR ≈0.1059, near-median share ≈0.1014. Not nearly constant.
- XAUUSD H1：n=8269, median ≈0.2622, std ≈0.0779, IQR ≈0.1059, near-median share ≈0.0947. Not nearly constant.

Neighbor Spearman/inversion on the strategy level stayed empty, including versus #1176, #1173, and held last-step sign agreement.
- EURUSD：held last-step Spearman ≈−0.0215 inversion ≈0.5072；#1176 ≈0.0335／0.4882；#1173 ≈−0.0389／0.5111.
- XAUUSD：held last-step Spearman ≈0.0875 inversion ≈0.4708；#1176 ≈−0.0416／0.5121；#1173 ≈0.0919／0.4740.

The synthetic preview is not the desk gate.

## Screen
Cloud prescreen did not run and is not the seal. The runner imports `a6research.wave23_er_push_v1`, and that module is not in this checkout. `wave33_is_stable_v1` is also absent. No wave32 M5 npz cache is present. Public bars were not downloaded. No prescreen hit count is reported. Full 24 was not opened. This missing module is the same cloud limit as the earlier quote tips. It is not a prescreen fail and not a prescreen clear. The local desk runs the screen.

ENABLE=false. Claimable stays 0.2782. #1176 stays sealed. #1128 and pop stay held. Run-length and sign-run stay held. Last-step sign agreement stays held. No second class.

Do not merge.
