# quote-close-step-half-window-tercile-agree-proxy-shock-htf — Track 2 Q2HX

整理時間：2026-12-12 19:43（香港時間 UTC+8）  
Worker：cloud handoff for local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hx-quote-close-step-half-window-tercile-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. The local desk runs the screen and the seal.  
No hit count. Full 24 was not opened. Do not merge.

## 上游
- #1180 QCSHWALSA：local seal `THICK_EDGE_QCSHWALSAHTF_PASS_BELOW_0P61` 1/24 after local prescreen 3/6；seal `a5b064ceade15db06f714b565dbdedfc2280b3c1`
- Accepted head `35b91732432a63dc902a0d2f5180c4f3cfc67544`.
- This tip merge-base equals that accepted head.
- #1180 stays sealed. Do not replace #1180. Do not reopen absolute last-step size agreement.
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
- Pop stays held.

## 機制
- Live series：inside WIN=24, take the 24 closes. The window tercile uses the minimum and maximum close of those 24 closes.
- A flat window, whose close range is at most 1e-12, scores 0. Otherwise `close[11]` and `close[23]` are each placed in the lower, middle, or upper tercile of that window range. A location below one third is the lower tercile. A location below two thirds is the middle tercile. The live series is 1 when both half-end closes fall in the same tercile, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwta_z_level` calls `quote_close_step_half_window_tercile_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 1, period-6 sine = 1, period-8 sine = 0, period-12 sine = 1, period-2 alternation = 1, straight line = 0, static parabola = 0, two equal tones = 1, zero-variance = 0. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 1.
- Not held last-step sign agreement：period-6 scores 1 here and 0 on that held series, and a straight line scores 0 here and 1 on that held series. Not sealed #1180：period-6 scores 1 here and 0 on #1180, period-8 scores 0 here and 1 on #1180, and a straight line scores 0 here and 1 on #1180. Not sealed #1176：period-4, period-12, period-2, and the mixed window score 1 here and 0 on #1176.
- Modes：QcshwtaFail／QcshwtaClear／QcshwtaBoth
- Geometry assert：GEOM_OK. Early = 1.0, late ≈0.2917, std ≈0.4868. Early closes follow a period-6 sine, amplitude 0.020. Late closes follow the hash clock, seed 17, scale 0.008. Hash seed 3, both white clocks, and the bins clock on that early path fail the late gate. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs. A monotonic rescale is held when |Spearman| ≥ 0.995, or pair inversion ≤ 0.01 or ≥ 0.99.

## Geometry vs neighbors
- Versus sealed #1158 close half-window agreement, mean abs ≈0.2157, Spearman ≈0.5465, inversion ≈0.0759.
- Versus sealed #1160 close-step half-window bin agreement, mean abs ≈0.2208, Spearman ≈0.5442, inversion ≈0.0765.
- Versus sealed #1162 centroid-bin agreement, mean abs ≈0.2284, Spearman ≈0.5157, inversion ≈0.0882.
- Versus sealed #1152 harmonic share, mean abs ≈0.2386, Spearman ≈0.6214, inversion ≈0.1466.
- Versus sealed #1171 largest-step side agreement, mean abs ≈0.2690, Spearman ≈0.4197, inversion ≈0.1325.
- Versus sealed #1180 absolute last-step size agreement, mean abs ≈0.4112, Spearman ≈0.2365, inversion ≈0.2594.
- Versus sealed #1173 displacement-sign agreement, mean abs ≈0.4289, Spearman ≈0.0960, inversion ≈0.4008.
- Versus sealed #1176 last-step size-change agreement, mean abs ≈0.4416, Spearman ≈0.0909, inversion ≈0.4072.
- Versus held last-step sign agreement, mean abs ≈0.4315, Spearman ≈0.0626, inversion ≈0.4324. The inversion hold does not fire.
- 96 compared screens, including sealed #1180. No compared screen has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99. The largest absolute Spearman is ≈0.7363 versus close-step shrink share. The inversion closest to a hold is ≈0.9526 versus close-in-prior-body. Both stay inside the hold cuts.
- The handed sealed #1180 series matches the sealed #1180 module on the geometry path, maxdiff 0, n=394. The handed sealed #1176 series matches the sealed #1176 module on the same path, maxdiff 0, n=394.

## Screen
Cloud prescreen did not run and is not the seal. The runner imports `a6research.wave23_er_push_v1`, and that module is not in this checkout. `wave33_is_stable_v1` is also absent. No wave32 M5 npz cache is present. Public bars were not downloaded. No prescreen hit count is reported. Full 24 was not opened. This missing module is the same cloud limit as the earlier quote tips. It is not a prescreen fail and not a prescreen clear. The local desk runs the screen.

ENABLE=false. Claimable stays 0.2782. #1180 stays sealed. #1176 stays sealed. #1128 and pop stay held. Run-length and sign-run stay held. Last-step sign agreement stays held. No second class.

Do not merge.
