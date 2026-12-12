# quote-close-step-half-window-open-end-size-agree-proxy-shock-htf — Track 2 Q2IB

整理時間：2026-12-12 20:20（香港時間 UTC+8）  
Worker：cloud tip，handed for the local desk seal  
Branch：`cursor/q2ib-quote-close-step-half-window-open-end-size-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. The local desk runs the screen.  
Do not merge.

## 上游
- #1189 QCSHWLTASA：local seal `THICK_EDGE_QCSHWLTASAHTF_ZERO_FAMILY_EXHAUSTED` 0/24 after local prescreen 4/6. Best nonpass ≈0.1515%/day, e_is negative, not admitted. Seal `24ccdf9e8b5d2651ef4dd7e12416977cce4132c6`
- Accepted head `91589d6f4defafd32967eddbd744a4953cc10fb2`.
- This tip merge-base equals that accepted head.
- #1189 stays sealed. Do not replace #1189. Do not reopen last-two absolute-size agreement.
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
- Quarter displacement, first-size, and early-size stay unopened.
- Pop stays held.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half compares its last absolute close step with its first absolute close step.
- A half with no size-change sign, including a half whose first and last absolute steps differ by at most 1e-12, scores the window 0. Otherwise a half is 1 when the last absolute step grew versus the first, and -1 when it shrank. The live series is 1 when both halves share that grow or shrink sign, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwoesa_z_level` calls `quote_close_step_half_window_open_end_size_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 0, period-6 sine = 1, period-8 sine = 1, period-12 sine = 1, period-2 alternation = 0, straight line = 0, static parabola = 0, two equal tones = 1, zero-variance = 0. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 1.
- Not sealed #1189：period-4, period-2, and a straight line score 0 here and 1 on #1189.
- Not sealed #1187：period-6 and period-12 score 1 here and 0 on #1187. Period-8 scores 1 here and 1 on #1187, so that window does not separate them.
- Not sealed #1185：period-6, period-8, period-12, and two equal tones score 1 here and 0 on #1185.
- Not sealed #1183：period-4, period-12, and period-2 score 0 here and 1 on #1183. Period-8 scores 1 here and 0 on #1183.
- Not sealed #1180：period-4, period-2, and a straight line score 0 here and 1 on #1180. Period-6 scores 1 here and 0 on #1180.
- Not sealed #1176：period-8 scores 1 here and 0 on #1176. Period-4, period-6, period-12, period-2, a straight line, and the mixed window match #1176, so those windows do not separate the series. Period-8 separates them.
- Not held last-step sign agreement：period-4, period-2, and a straight line score 0 here and 1 on that held series. Period-6 and period-8 score 1 here and 0 on that held series. Period-12 scores 1 on both, so that window does not separate them.
- Modes：QcshwoesaFail／QcshwoesaClear／QcshwoesaBoth
- Geometry assert：GEOM_OK when the handed module matches the scan. Early = 0.6625, late ≈0.2333, std ≈0.4963. Early closes follow a period-6 sine, amplitude 0.020. Late closes follow the hash clock, seed 3, scale 0.008. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs. A monotonic rescale is held when |Spearman| ≥ 0.995, or pair inversion ≤ 0.01 or ≥ 0.99.

## Geometry vs neighbors
- Versus sealed #1176 last-step size-change agreement, mean abs ≈0.2005, Spearman ≈0.5922, inversion ≈0.0606.
- Versus sealed #1189 last-two absolute-size agreement, mean abs ≈0.3198, Spearman ≈0.3759, inversion ≈0.1643.
- Versus sealed #1171 largest-step side agreement, mean abs ≈0.3528, Spearman ≈0.3446, inversion ≈0.1696.
- Versus sealed #1162 centroid-bin agreement, mean abs ≈0.3604, Spearman ≈0.3053, inversion ≈0.2116.
- Versus sealed #1180 absolute last-step size agreement, mean abs ≈0.4645, Spearman ≈0.0317, inversion ≈0.4661.
- Versus sealed #1166 sign-change agreement, mean abs ≈0.4518, Spearman ≈0.0716, inversion ≈0.4267.
- Versus sealed #1187 second-last size agreement, mean abs ≈0.5051, Spearman ≈-0.0273, inversion ≈0.5278.
- Versus sealed #1183 tercile agreement, mean abs ≈0.5076, Spearman ≈0.0441, inversion ≈0.4501.
- Versus sealed #1185 mid-size agreement, mean abs ≈0.5102, Spearman ≈-0.0363, inversion ≈0.5369.
- Versus held last-step sign agreement, mean abs ≈0.6193, Spearman ≈-0.2105, inversion ≈0.7132.
- 100 compared screens on the handed module, excluding the live series, including sealed #1189, sealed #1187, sealed #1185, sealed #1183, sealed #1180, and sealed #1176. No compared screen has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99. The largest absolute Spearman is ≈0.5922 versus sealed #1176. The inversion closest to a hold is ≈0.0606 versus sealed #1176. Both stay inside the hold cuts. The monotonic rescale hold does not fire.
- The handed sealed #1189, #1187, #1185, #1183, #1180, and #1176 series match those sealed modules on the geometry path, maxdiff 0, n=394. The handed live series matches the handoff definition on that path, maxdiff 0, n=394.
- This hash path is the only named open-end survivor. Hash period-6 amp 0.010 and both bins period-6 paths clear geometry and stay inside the mean-abs hold versus sealed #1176. Period-8 and period-12 hash and bins paths fail the neighbor hold, including versus sealed #1189.

## Screen
Cloud screen did not run and is not the seal. `a6research.wave23_er_push_v1` and `wave33_is_stable_v1` are absent. No wave32 M5 npz cache is present. Public bars were not downloaded. No prescreen hit count is reported. Full 24 was not opened. The local desk runs the screen.

Runner next family, not opened：`next-class-chosen-at-seal`. No second class. #1189 stays sealed. #1187 stays sealed. #1185 stays sealed. #1183 stays sealed. #1180 stays sealed. #1176 stays sealed. #1128 stays held. Pop stays held. Run-length and sign-run stay held. Last-step sign agreement stays held. First-size and early-size stay unopened.

Do not merge. Cloud screen did not run.
