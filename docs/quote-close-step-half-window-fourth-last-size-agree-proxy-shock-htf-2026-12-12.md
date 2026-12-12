# quote-close-step-half-window-fourth-last-size-agree-proxy-shock-htf — Track 2 Q2IC

整理時間：2026-12-12 20:36（香港時間 UTC+8）  
Worker：cloud handoff for the local desk seal  
Branch：`cursor/q2ic-quote-close-step-half-window-fourth-last-size-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local desk seal is still required.  
Do not merge.

## 上游
- #1191 QCSHWOESA：local seal `THICK_EDGE_QCSHWOESAHTF_PRQCSHWOESASEEN_FAIL` 0/6. Full 24 stayed closed. Best nonpass ≈0.0130%/day, e_is negative, not admitted. Seal `51e2b32b63f3fd48561f08ecb1d5d8aa461350b4`
- Accepted head `aa30ad51e7e08e3835ab674133bc3dbaa1ab0bef`.
- This tip merge-base equals that accepted head.
- #1191 stays sealed. Do not replace #1191. Do not reopen open-end size agreement.
- #1189 stays sealed. Do not reopen last-two absolute-size agreement.
- #1187 stays sealed. Do not reopen second-last size agreement.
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
- Third-last size-change agreement stays held. It reprints sealed #1176.
- Quarter displacement, largest absolute-step size, half mean absolute-step size, half close-range, and half-end versus half-median stay closed.
- First-size and early-size stay unopened.
- Pop stays held.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half compares its fourth-last absolute close step with the absolute step before it. For the first half that comparison is `abs(close[8] − close[7])` against `abs(close[7] − close[6])`. For the last half it is `abs(close[20] − close[19])` against `abs(close[19] − close[18])`.
- A half with no size-change sign, including a half whose two absolute steps differ by at most 1e-12, scores the window 0. Otherwise a half is 1 when the later absolute step grew, and -1 when it shrank. The live series is 1 when both halves share that grow or shrink sign, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwflsa_z_level` calls `quote_close_step_half_window_fourth_last_size_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 0, period-6 sine = 1, period-8 sine = 1, period-12 sine = 1, period-2 alternation = 0, straight line = 0, static parabola = 0, two equal tones = 0, zero-variance = 0. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 1.
- Not sealed #1191：two equal tones score 0 here and 1 on #1191. Period-8 and period-12 score 1 on both, so those windows do not separate them.
- Not sealed #1189：period-4, period-2, a straight line, and two equal tones score 0 here and 1 on #1189.
- Not sealed #1187：period-6 and period-12 score 1 here and 0 on #1187. Period-8 scores 1 on both, so that window does not separate them. Two equal tones score 0 here and 1 on #1187.
- Not sealed #1185：period-6, period-8, and period-12 score 1 here and 0 on #1185.
- Not sealed #1183：period-4 and period-2 score 0 here and 1 on #1183. Period-8 scores 1 here and 0 on #1183. Period-12 scores 1 on both, so that window does not separate them. Two equal tones score 0 here and 1 on #1183.
- Not sealed #1180：period-4, period-2, a straight line, and two equal tones score 0 here and 1 on #1180. Period-6 scores 1 here and 0 on #1180.
- Not sealed #1176：period-8 scores 1 here and 0 on #1176. Two equal tones score 0 here and 1 on #1176. Period-4, period-6, period-12, period-2, a straight line, and the mixed window match #1176, so those windows do not separate the series.
- Not sealed close half-window bin agreement or sealed close-path tortuosity：those screens score 1 on period-4, period-6, period-8, period-12, period-2, a straight line, the static parabola, two equal tones, and the mixed window, and 0 on the flat window. This series scores 0 on period-4, period-2, the straight line, and the static parabola.
- Not held last-step sign agreement：period-4, period-2, and a straight line score 0 here and 1 on that held series. Period-6 and period-8 score 1 here and 0 on that held series. Period-12 scores 1 on both, so that window does not separate them. Two equal tones score 0 here and 1 on that held series.
- Modes：QcshwflsaFail／QcshwflsaClear／QcshwflsaBoth
- Geometry assert：GEOM_OK when the handed module matches the scan. Early = 0.6625, late ≈0.3333, std ≈0.4997. Early closes follow a period-6 sine, amplitude 0.020. Late closes follow the bins clock, bins 2 through 5. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs. A monotonic rescale is held when |Spearman| ≥ 0.995, or pair inversion ≤ 0.01 or ≥ 0.99.

## Geometry vs neighbors
- Versus sealed #1171 largest-step side agreement, mean abs ≈0.2411, Spearman ≈0.5414, inversion ≈0.0661.
- Versus sealed #1191 open-end size agreement, mean abs ≈0.2665, Spearman ≈0.4687, inversion ≈0.1109.
- Versus sealed #1173 displacement-sign agreement, mean abs ≈0.2767, Spearman ≈0.4461, inversion ≈0.1278.
- Versus sealed #1176 last-step size-change agreement, mean abs ≈0.2868, Spearman ≈0.4256, inversion ≈0.1395.
- Versus sealed #1189 last-two absolute-size agreement, mean abs ≈0.3731, Spearman ≈0.2624, inversion ≈0.2507.
- Versus sealed #1158 close half-window bin agreement, mean abs ≈0.3832, Spearman ≈0.2451, inversion ≈0.2634.
- Versus sealed #1183 tercile agreement, mean abs ≈0.3756, Spearman ≈0.3166, inversion ≈0.1553.
- Versus sealed #1185 mid-size agreement, mean abs ≈0.4822, Spearman ≈0.0343, inversion ≈0.4657.
- Versus sealed close-path tortuosity, mean abs ≈0.5169, Spearman ≈0.0287, inversion ≈0.4749.
- Versus sealed #1180 absolute last-step size agreement, mean abs ≈0.5279, Spearman ≈-0.0710, inversion ≈0.5747.
- Versus sealed #1187 second-last size agreement, mean abs ≈0.5761, Spearman ≈-0.1540, inversion ≈0.6507.
- 101 compared screens on the handed module, excluding the live series, including sealed #1191, sealed #1189, sealed #1187, sealed #1185, sealed #1183, sealed #1180, sealed #1176, sealed close half-window bin agreement, and sealed close-path tortuosity. No compared screen has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99. The largest absolute Spearman is ≈0.5414 versus sealed #1171. The inversion closest to a hold is ≈0.0661 versus sealed #1171. Both stay inside the hold cuts. The monotonic rescale hold does not fire.
- The handed sealed #1191, #1189, #1187, #1185, #1183, #1180, and #1176 series match those sealed modules on the geometry path, maxdiff 0, n=394. The handed live series matches the handoff definition on that path, maxdiff 0, n=394.
- This bins path is the widest named fourth-last survivor. Bins period-6 amp 0.010 and both bins period-12 paths also clear. Hash period-6 and period-12 paths clear geometry and stay inside the mean-abs hold versus sealed #1176.

## Screen
Cloud modules `wave23_er_push_v1` and `wave33_is_stable_v1` are absent. Standing M5 bars are absent. The cloud screen did not run. Public bars were not downloaded. No hit count. Handed for the local desk seal. Cloud screen is not the seal.

Runner next family, not opened：`next-class-chosen-at-seal`. Fifth-last size-change agreement identity reprints sealed #1185 and stays closed. Open-end magnitude agreement stayed identity-distinct and was not gated. No second class. ENABLE=false. Claimable stays 0.2782. #1128 and pop stay held. Do not merge.
