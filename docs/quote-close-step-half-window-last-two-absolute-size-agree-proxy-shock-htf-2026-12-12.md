# quote-close-step-half-window-last-two-absolute-size-agree-proxy-shock-htf — Track 2 Q2IA

整理時間：2026-12-12 20:12（香港時間 UTC+8）  
Worker：cloud tip. Cloud screen is not the seal.  
Branch：`cursor/q2ia-quote-close-step-half-window-last-two-absolute-size-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. The local desk runs the screen.  
Do not merge.

## 上游
- #1187 QCSHWSLSA：local seal `THICK_EDGE_QCSHWSLSAHTF_ZERO_FAMILY_EXHAUSTED` 0/24 after local prescreen 2/6. Best nonpass ≈0.0293%/day, not admitted. Seal `955f5dcd53f30d55a32cbd0554a1941eed12266c`
- Accepted head `efd3652ba690dc136f599af29c818b51a40eac89`.
- This tip merge-base equals that accepted head.
- #1187 stays sealed. Do not replace #1187. Do not reopen second-last size agreement.
- #1185 stays sealed. Do not reopen mid-size agreement.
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
- Open-end size stays unopened.
- Pop stays held.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. The first half's last two absolute steps are `abs(close[11] - close[10])` and `abs(close[10] - close[9])`. The last half's last two absolute steps are `abs(close[23] - close[22])` and `abs(close[22] - close[21])`. Each half keeps the larger of those two absolute steps.
- A window whose larger kept step is at most 1e-12 scores 0. Otherwise the live series is 1 when the two kept steps differ by at most one quarter of the larger kept step, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwltasa_z_level` calls `quote_close_step_half_window_last_two_absolute_size_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 1, period-6 sine = 1, period-8 sine = 1, period-12 sine = 1, period-2 alternation = 1, straight line = 1, static parabola = 0, two equal tones = 1, zero-variance = 0. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 1.
- Not sealed #1187：period-4, period-6, period-12, period-2, and a straight line score 1 here and 0 on #1187.
- Not sealed #1185：period-4, period-6, period-8, period-12, period-2, a straight line, and two equal tones score 1 here and 0 on #1185.
- Not sealed #1183：period-8 and a straight line score 1 here and 0 on #1183.
- Not sealed #1180：period-6 scores 1 here and 0 on #1180.
- Not sealed #1176：period-4, period-8, and period-2 score 1 here and 0 on #1176. Period-6 and period-12 score 1 here and 1 on #1176, so those two windows do not separate them. The named separating windows still separate the series.
- Modes：QcshwltasaFail／QcshwltasaClear／QcshwltasaBoth
- Geometry assert：GEOM_OK. Early = 1.0000, late = 0.2750, std ≈0.4949. Early closes follow a period-6 sine, amplitude 0.020. Late closes follow the white clock, seed 17, scale 0.012. Only late bars consume the white generator. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs. A monotonic rescale is held when |Spearman| ≥ 0.995, or pair inversion ≤ 0.01 or ≥ 0.99.

## Geometry vs neighbors
- Versus close half-window bin agreement, mean abs ≈0.2081, Spearman ≈0.5758, inversion ≈0.0664.
- Versus close-step half-window bin agreement, mean abs ≈0.2107, Spearman ≈0.5668, inversion ≈0.0674.
- Versus sealed #1152 harmonic share, mean abs ≈0.2224, Spearman ≈0.6795, inversion ≈0.1211.
- Versus sealed #1183 tercile agreement, mean abs ≈0.2234, Spearman ≈0.5417, inversion ≈0.0704.
- Versus sealed #1171 largest-step side agreement, mean abs ≈0.2437, Spearman ≈0.5060, inversion ≈0.0717.
- Versus sealed #1162 centroid-bin agreement, mean abs ≈0.2538, Spearman ≈0.4763, inversion ≈0.1032.
- Versus sealed #1180 absolute last-step size agreement, mean abs ≈0.2716, Spearman ≈0.4974, inversion ≈0.0807.
- Versus sealed #1166 sign-change agreement, mean abs ≈0.3858, Spearman ≈0.2809, inversion ≈0.2206.
- Versus sealed #1185 mid-size agreement, mean abs ≈0.4137, Spearman ≈0.1537, inversion ≈0.3475.
- Versus sealed #1187 second-last size agreement, mean abs ≈0.4239, Spearman ≈0.1329, inversion ≈0.3672.
- Versus sealed #1176 last-step size-change agreement, mean abs ≈0.4645, Spearman ≈0.0498, inversion ≈0.4493.
- Versus held last-step sign agreement, mean abs ≈0.4239, Spearman ≈0.1255, inversion ≈0.3731.
- 99 compared screens on the handed module, excluding the live series, including sealed #1187, sealed #1185, sealed #1183, sealed #1180, and sealed #1176. No compared screen has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99. The largest absolute Spearman is ≈0.6998 versus close-open path entropy. The inversion closest to a hold is ≈0.0664 versus close half-window bin agreement. Both stay inside the hold cuts. The monotonic rescale hold does not fire.
- The handed sealed #1187, #1185, #1183, #1180, and #1176 series match those sealed modules on the geometry path, maxdiff 0, n=394. The handed live series matches the handoff definition on that path, maxdiff 0, n=394.

## Screen
Cloud prescreen did not run and is not the seal. The cloud checkout lacked `a6research.wave23_er_push_v1` and `a6research.wave33_is_stable_v1`. No wave32 M5 npz cache is present. Public bars were not downloaded. No prescreen hit count is reported. Full 24 was not opened. The local desk runs the screen.

Runner next family, not opened：`next-class-chosen-at-seal`. No second class. #1187 stays sealed. #1185 stays sealed. #1183 stays sealed. #1180 stays sealed. #1176 stays sealed. #1128 stays held. Pop stays held. Run-length and sign-run stay held. Last-step sign agreement stays held. Open-end size stays unopened.

Do not merge. Cloud screen did not run. Hold this tip for the local desk seal.
