# quote-close-step-half-window-open-end-magnitude-agree-proxy-shock-htf — Track 2 Q2ID

整理時間：2026-12-12 20:50（香港時間 UTC+8）  
Worker：cloud handoff · Exness M5  
Branch：`cursor/q2id-quote-close-step-half-window-open-end-magnitude-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. The local desk seal is still required.  
Do not merge.

## 上游
- #1193 QCSHWFLSA：local seal `THICK_EDGE_QCSHWFLSAHTF_PASS_BELOW_0P61` 2/24 after local prescreen 4/6. Best passer ≈0.0333%/day, below 0.611%/day, not admitted. Seal `f53dec52e8bfb04f842effa89e7ae6df3892cbfe`
- Accepted head `22a7dc6e905513ef2e636537a5ea7d6ab29eec1d`.
- This tip merge-base equals that accepted head.
- #1193 stays sealed. Do not replace #1193. Do not reopen fourth-last size agreement.
- #1191 stays sealed. Do not reopen open-end size agreement.
- #1189 stays sealed. Do not reopen last-two absolute-size agreement.
- #1187 stays sealed. Do not reopen second-last size agreement.
- #1185 stays sealed. Do not reopen mid-size agreement.
- #1183 stays sealed. Do not reopen tercile agreement.
- #1180 stays sealed. Do not reopen absolute last-step size agreement.
- #1176 stays sealed. Do not reopen last-step size-change agreement.
- #1192 stays sealed. Do not reopen half-window size ratio.
- #1128 modal share stays held. Tip `1797b2b1760632bd636d627d14479ff2514034ac` is not an ancestor.
- #1104 head `a3c21dc25f791e8cfe578abafa28146e1768374f` is not an ancestor.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- Run-length agreement and sign-run stay held. They are not this tip.
- Last-step sign agreement stays held. It is not this tip.
- Third-last size-change agreement stays held. It reprints sealed #1176.
- Fifth-last size-change agreement stays closed. It reprints sealed #1185.
- First-size reprints sealed #1191 and stays unopened. Early-size reprints sealed #1176 and stays unopened.
- Pop stays held.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half measures the absolute size of the change from its first absolute close step to its last absolute close step. For the first half that magnitude is `abs(abs(close[11] − close[10]) − abs(close[1] − close[0]))`. For the last half it is `abs(abs(close[23] − close[22]) − abs(close[13] − close[12]))`.
- A window whose larger open-end change magnitude is at most 1e-12 scores 0. Otherwise the live series is 1 when the two magnitudes differ by at most one quarter of the larger magnitude, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwoema_z_level` calls `quote_close_step_half_window_open_end_magnitude_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 0, period-6 sine = 1, period-8 sine = 1, period-12 sine = 1, period-2 alternation = 0, straight line = 0, static parabola = 1, two equal tones = 1, zero-variance = 0. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 1.
- Not sealed #1193：the static parabola and two equal tones score 1 here and 0 on #1193.
- Not sealed #1191：the static parabola scores 1 here and 0 on #1191. Two equal tones score 1 on both, so that window does not separate them.
- Not sealed #1189：period-4, period-2, and a straight line score 0 here and 1 on #1189.
- Not sealed #1187：period-6 and period-12 score 1 here and 0 on #1187. Period-8 scores 1 on both, so that window does not separate them.
- Not sealed #1185：period-6, period-8, and period-12 score 1 here and 0 on #1185.
- Not sealed #1183：period-4 and period-2 score 0 here and 1 on #1183. Period-8 scores 1 here and 0 on #1183. Period-12 scores 1 on both, so that window does not separate them.
- Not sealed #1180：period-4, period-2, and a straight line score 0 here and 1 on #1180. Period-6 scores 1 here and 0 on #1180.
- Not sealed #1176：period-8 scores 1 here and 0 on #1176.
- Not sealed close half-window bin agreement：that screen scores 1 on period-4, period-2, and the straight line. This series scores 0 on those windows.
- Not sealed close-path tortuosity：the identity reprint scores 1 on period-4, period-2, and the straight line. This series scores 0 on those windows.
- Modes：QcshwoemaFail／QcshwoemaClear／QcshwoemaBoth
- Geometry assert：GEOM_OK when the handed module matches the scan. Early = 0.6625, late ≈0.1083, std ≈0.4808. Early closes follow a period-6 sine, amplitude 0.020. Late closes follow the white clock, seed 3 and scale 0.012. Only the late bars consume the generator. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs. A monotonic rescale is held when |Spearman| ≥ 0.995, or pair inversion ≤ 0.01 or ≥ 0.99.

## Geometry vs neighbors
- Versus sealed #1193 fourth-last size agreement, mean abs ≈0.2741, Spearman ≈0.5192, inversion ≈0.0537.
- Versus sealed close half-window bin agreement, mean abs ≈0.2843, Spearman ≈0.4669, inversion ≈0.0953.
- Versus sealed #1191 open-end size agreement, mean abs ≈0.2893, Spearman ≈0.4986, inversion ≈0.0590.
- Versus sealed #1189 last-two absolute-size agreement, mean abs ≈0.2970, Spearman ≈0.4805, inversion ≈0.0702.
- Versus sealed #1176 last-step size-change agreement, mean abs ≈0.2995, Spearman ≈0.4658, inversion ≈0.0833.
- Versus sealed #1173 displacement-sign agreement, mean abs ≈0.3046, Spearman ≈0.4551, inversion ≈0.0897.
- Versus sealed #1183 tercile agreement, mean abs ≈0.3909, Spearman ≈0.3512, inversion ≈0.1270.
- Versus sealed #1180 absolute last-step size agreement, mean abs ≈0.4213, Spearman ≈0.1026, inversion ≈0.3931.
- Versus sealed #1171 largest-step side agreement, mean abs ≈0.4213, Spearman ≈0.3356, inversion ≈0.1099.
- Versus sealed #1185 mid-size agreement, mean abs ≈0.5787, Spearman ≈−0.1216, inversion ≈0.6248.
- Versus sealed #1187 second-last size agreement, mean abs ≈0.5863, Spearman ≈−0.1390, inversion ≈0.6417.
- Versus sealed close-path tortuosity, mean abs ≈0.6185, Spearman ≈0.4871, inversion ≈0.1833.
- Versus held last-step sign agreement, mean abs ≈0.5787, Spearman ≈−0.1299, inversion ≈0.6326.
- 102 compared screens on the handed module, excluding the live series, including sealed #1193, sealed #1191, sealed #1189, sealed #1187, sealed #1185, sealed #1183, sealed #1180, sealed #1176, sealed close half-window bin agreement, and sealed close-path tortuosity. No compared screen has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99. The largest absolute Spearman is ≈0.5969 versus absolute-step size persistence. The inversion closest to a hold is ≈0.0537 versus sealed #1193. Both stay inside the hold cuts. The monotonic rescale hold does not fire.
- The handed sealed #1193, #1191, #1189, #1187, #1185, #1183, #1180, and #1176 series match those sealed modules on the geometry path, maxdiff 0, n=394. The handed live series matches the handoff definition on that path, maxdiff 0, n=394.
- This white path is the widest named open-end magnitude survivor. Five other named paths also clear. Both bins period-6 paths clear geometry and stay inside the mean-abs hold versus sealed #1176, sealed #1193, sealed #1191, and sealed #1173.

## Screen
Cloud screen did not run and is not the seal. Cloud modules `wave23_er_push_v1` and `wave33_is_stable_v1` are absent. Standing M5 bars are absent. Public bars were not downloaded. No hit count. The local desk must run the screen and the seal.

Identity, geometry, and neighbor gates cleared before any screen. Sixth-last size-change agreement identity reprints sealed #1193 and stays closed. Seventh-last and ninth-last size-change agreement identity reprint sealed #1176 and stay closed. Eighth-last size-change agreement identity reprints sealed #1187 and stays closed. Tenth-last size-change agreement identity reprints sealed #1191 and stays closed. First-size and early-size stay unopened. Runner next family: `next-class-chosen-at-seal`.

Do not merge. #1128 and pop stay held. Claimable stays 0.2782.
