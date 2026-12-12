# quote-close-step-half-window-second-last-size-agree-proxy-shock-htf — Track 2 Q2HZ

整理時間：2026-12-12 20:02（香港時間 UTC+8）  
Worker：cloud tip handoff · standing bars absent  
Branch：`cursor/q2hz-quote-close-step-half-window-second-last-size-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Hold this tip for the local desk seal.  
Do not merge.

## 上游
- #1185 QCSHWMSA：local seal `THICK_EDGE_QCSHWMSAHTF_PASS_BELOW_0P61` 2/24. Best passer ≈0.0231%/day, below 0.611%/day. Seal `4562bfb28af962291617deccbc9d3a137e03dcff`
- Accepted head `b2c0bd47f69bf06801f0bcd437f432739b91981a`.
- This tip merge-base equals that accepted head.
- #1185 stays sealed. Do not replace #1185. Do not reopen mid-size agreement.
- #1183 stays sealed. Do not reopen tercile agreement.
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
- Last-step sign agreement stays held. It is not this tip.
- Quarter displacement, first-size, and early-size stay unopened.
- Open-end size and last-two absolute-size stay unopened.
- Pop stays held.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half has 11 absolute close steps. The second-last consecutive pair of a half is absolute step index 8 and absolute step index 9. For the first half those steps are `abs(close[9] - close[8])` and `abs(close[10] - close[9])`. For the last half those steps are `abs(close[21] - close[20])` and `abs(close[22] - close[21])`.
- A pair with no size-change sign, including a pair whose two absolute steps are equal within 1e-12, scores that half as 0 and the window as 0. Otherwise the half scores 1 when the later absolute step grew and -1 when it shrank. The live series is 1 when both halves have the same grow or shrink sign, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwslsa_z_level` calls `quote_close_step_half_window_second_last_size_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 0, period-6 sine = 0, period-8 sine = 1, period-12 sine = 0, period-2 alternation = 0, straight line = 0, static parabola = 0, two equal tones = 1, zero-variance = 0. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 1.
- Not sealed #1185：two equal tones score 1 here and 0 on #1185. Period-8 scores 1 here and 0 on #1185.
- Not sealed #1183：period-4, period-6, period-12, period-2, and two equal tones score differently. Period-8 scores 1 here and 0 on #1183. Two equal tones score 1 on both.
- Not sealed #1180：period-4, period-12, period-2, and a straight line score 0 here and 1 on #1180.
- Not sealed #1176：period-6 and period-12 score 0 here and 1 on the sealed #1176 module. Period-8 scores 1 here and 0 on #1176.
- Modes：QcshwslsaFail／QcshwslsaClear／QcshwslsaBoth
- Geometry assert：GEOM_OK. Early = 0.6625, late ≈0.3333, std ≈0.4996. Early closes follow a period-12 sine, amplitude 0.020. Late closes follow the bins clock, bins 2 through 5. White seed 3 late = 0.525 and white seed 17 late ≈0.5667, both on that early path, fail the late gate. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs. A monotonic rescale is held when |Spearman| ≥ 0.995, or pair inversion ≤ 0.01 or ≥ 0.99.

## Geometry vs neighbors
- Versus sealed #1166 sign-change agreement, mean abs ≈0.2614, Spearman ≈0.4837, inversion ≈0.1046.
- Versus sealed #1185 mid-size agreement, mean abs ≈0.2665, Spearman ≈0.4662, inversion ≈0.1169.
- Versus sealed #1180 absolute last-step size agreement, mean abs ≈0.2944, Spearman ≈0.4108, inversion ≈0.1484.
- Versus sealed #1162 centroid-bin agreement, mean abs ≈0.3376, Spearman ≈0.3475, inversion ≈0.1765.
- Versus sealed #1171 largest-step side agreement, mean abs ≈0.3604, Spearman ≈0.2971, inversion ≈0.2175.
- Versus sealed #1152 harmonic share, mean abs ≈0.3841, Spearman ≈0.3056, inversion ≈0.2946.
- Versus sealed #1176 last-step size-change agreement, mean abs ≈0.4873, Spearman ≈0.0238, inversion ≈0.4762.
- Versus sealed #1183 tercile agreement, mean abs ≈0.5533, Spearman ≈-0.0999, inversion ≈0.6143.
- Versus held last-step sign agreement, mean abs ≈0.4188, Spearman ≈0.1792, inversion ≈0.3194.
- 98 compared screens on the handed module, excluding the live series, including sealed #1185, sealed #1183, sealed #1180, and sealed #1176. No compared screen has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99. The largest absolute Spearman is ≈0.4837 versus sign-change agreement. The inversion closest to a hold is ≈0.1046 versus sign-change agreement. Both stay inside the hold cuts. The monotonic rescale hold does not fire.
- The handed sealed #1185 series matches the sealed #1185 module on the geometry path. The handed sealed #1183, #1180, and #1176 series match those sealed modules on the same path.

## Screen
Cloud prescreen did not run and is not the seal. The cloud checkout lacks `a6research.wave23_er_push_v1` and `a6research.wave33_is_stable_v1`. No wave32 M5 npz cache is present. Public bars were not downloaded. No prescreen hit count. Full 24 was not opened. The local desk runs the screen.

Runner next family, not opened：`next-class-chosen-at-seal`. No second class. #1185 stays sealed. #1183 stays sealed. #1180 stays sealed. #1176 stays sealed. #1128 stays held. Pop stays held. Run-length and sign-run stay held. Last-step sign agreement stays held.
Do not merge. Cloud screen is not the seal.
