# quote-close-step-half-window-open-end-size-agree-proxy-shock-htf — Track 2 Q2IB

整理時間：2026-12-12 20:25（香港時間 UTC+8）  
Worker：local desk seal DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2ib-quote-close-step-half-window-open-end-size-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. The local desk ran the screen and the seal.  
Local prescreen admitted 0/6. Full 24 stayed closed. Do not merge.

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
Cloud screen did not run and is not the seal. The local desk ran the screen.
Identity recheck cleared before the screen. Handed live series matches the handoff definition, maxdiff 0 on EURUSD n=8318 and on XAUUSD n=8315. Strategy level matches the rebuilt rolling level, maxdiff 0. Kept sealed #1189, #1187, #1185, #1183, #1180, and #1176 series match those sealed modules, maxdiff 0. Geometry assert GEOM_OK. Identity reprint matches the handoff: period-4 = 0, period-6 = 1, period-8 = 1, period-12 = 1, period-2 = 0, straight line = 0, static parabola = 0, two equal tones = 1, flat = 0, mixed window = 1. Period-4, period-2, and a straight line score 0 here and 1 on sealed #1189. Period-6 and period-12 score 1 here and 0 on sealed #1187. Period-6, period-8, period-12, and two equal tones score 1 here and 0 on sealed #1185. Period-4 and period-2 score 0 here and 1 on sealed #1183, and period-8 scores 1 here and 0 on sealed #1183. Period-12 scores 1 here and 1 on sealed #1183, so that named window does not separate them. Period-4, period-2, and a straight line score 0 here and 1 on sealed #1180, and period-6 scores 1 here and 0 on sealed #1180. Period-8 scores 1 here and 0 on sealed #1176. Period-4, period-2, and a straight line score 0 here and 1 on held last-step sign agreement, and period-6 and period-8 score 1 here and 0 on that held series. The mixed window scores 1 on this series and on the sealed neighbors, so that window does not separate them. The named separating windows still separate the series. The rescale hold is the identity stop.

Geometry reprint early = 0.6625, late ≈0.2333, std ≈0.4963, n=394. Versus sealed #1176 mean abs ≈0.200508, Spearman ≈0.592246, inversion ≈0.064806. Versus sealed #1189 mean abs ≈0.319797, Spearman ≈0.375898, inversion ≈0.162712. Versus sealed #1171 ≈0.352792 / 0.344596 / 0.167483. Versus sealed #1162 ≈0.360406 / 0.305275 / 0.224482. Versus sealed #1166 ≈0.451777 / 0.071564 / 0.445104. Versus sealed #1180 ≈0.464467 / 0.031747 / 0.465971. Versus sealed #1187 ≈0.505076 / −0.027309 / 0.524282. Versus sealed #1183 ≈0.507614 / 0.044134 / 0.456376. Versus sealed #1185 ≈0.510152 / −0.036327 / 0.539709. Versus held last-step sign agreement ≈0.619289 / −0.210492 / 0.707002. Complements stayed inside the gates. GEOM_HOLDS []. Mean abs stayed at or above 0.20. Spearman and inversion stayed inside the rescale gate.

Rolling level, local H1 resample min_children=4. Seed 1191. EURUSD n=8272 median ≈0.475694 std ≈0.037501 IQR ≈0.034722 near-median ≈0.344898. XAUUSD n=8269 median ≈0.482639 std ≈0.021306 IQR ≈0.022569 near-median ≈0.501270. Nearly constant did not fire. XAUUSD IQR stayed above 0.02.

Raw live series and rolling level were rechecked against sealed #1189, sealed #1187, sealed #1185, sealed #1183, sealed #1180, sealed #1176, held last-step sign agreement, and the other sealed quote series, including complements. Hold if |Spearman| ≥0.995 or pair inversion ≤0.01 or ≥0.99. RAW_HOLDS []. NEIGHBOR_HOLDS []. The monotonic rescale hold did not fire.
- Raw EURUSD versus held last-step sign agreement Spearman ≈−0.007169 inversion ≈0.515047. Versus #1189 ≈0.069081 / 0.425581. Versus #1187 ≈−0.004683 / 0.500715. Versus #1185 ≈−0.021900 / 0.521943. Versus #1183 ≈0.014347 / 0.495089. Versus #1180 ≈0.118434 / 0.337807. Versus #1176 ≈0.079084 / 0.400642.
- Raw XAUUSD versus held last-step sign agreement Spearman ≈0.003896 inversion ≈0.500200. Versus #1189 ≈0.035217 / 0.458807. Versus #1187 ≈0.007741 / 0.490176. Versus #1185 ≈0.001730 / 0.503569. Versus #1183 ≈−0.018843 / 0.532499. Versus #1180 ≈0.091599 / 0.379921. Versus #1176 ≈0.111658 / 0.374394.
- Rolling level EURUSD versus held last-step ≈−0.065194 / 0.519795. Versus #1189 ≈0.122384 / 0.458692. Versus #1187 ≈0.039481 / 0.488246. Versus #1185 ≈0.029911 / 0.492789. Versus #1183 ≈0.027059 / 0.489652. Versus #1180 ≈0.144727 / 0.455993. Versus #1176 ≈0.042417 / 0.488789.
- Rolling level XAUUSD versus held last-step ≈−0.047913 / 0.514974. Versus #1189 ≈−0.062149 / 0.522918. Versus #1187 ≈0.138216 / 0.439892. Versus #1185 ≈0.127150 / 0.443548. Versus #1183 ≈0.036502 / 0.479280. Versus #1180 ≈−0.064436 / 0.523094. Versus #1176 ≈0.144824 / 0.440446.
- Rolling-level mean abs is recorded and is not the local Spearman gate. EURUSD rolling-level mean abs versus #1189 ≈0.178065. XAUUSD rolling-level mean abs versus #1189 ≈0.144818. Those Spearman and inversion figures stayed inside the rescale gate. Raw live-series mean abs versus the named sealed neighbors stayed above 0.40 on both books. The local Spearman and inversion gate stayed clear.

Local prescreen hits **0／6**. EURUSD H1 Fail n_is=74 e_is=−0.0479 e_oos=+0.1058；Clear n_is=4 e_is=+0.3400 e_oos=−1.1600；Both n_is=74 e_is=−0.0479 e_oos=+0.1058. XAUUSD H1 Fail n_is=40 e_is=+0.2161 e_oos=−0.0885；Clear n_is=1 e_is=+1.9505 e_oos=0.0000；Both n_is=40 e_is=+0.2161 e_oos=−0.0885. Full 24 stayed closed. No cell has n_is≥50 and e_is>0.

Status：`THICK_EDGE_QCSHWOESAHTF_PRQCSHWOESASEEN_FAIL` **0／6**. Declared 24. Full 24 stayed closed. Best nonpass proxy ≈**0.0130%/day** on `EURUSD-QCSHWOESAHTF-H1-QcshwoesaFail-L24-M2-R48-TS48`, n_is=74, e_is=−0.0479, e_oos=+0.1058, proxy 0.00012966497821175588, not admitted. Claimable stays 0.2782. ENABLE=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_qcshwoesa_seal_run.log`. Local recheck log `research/evidence/_qcshwoesa_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_quote_close_step_half_window_open_end_size_agree_proxy_shock_htf_2026_12_12/`.

Runner next family, not opened：`next-class-chosen-at-seal`. No second class. #1189 stays sealed. #1187 stays sealed. #1185 stays sealed. #1183 stays sealed. #1180 stays sealed. #1176 stays sealed. #1128 stays held. Pop stays held. Run-length and sign-run stay held. Last-step sign agreement stays held. First-size and early-size stay unopened.

Local seal commit 51e2b32b63f3fd48561f08ecb1d5d8aa461350b4. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen did not run. First-size and early-size stay unopened.
