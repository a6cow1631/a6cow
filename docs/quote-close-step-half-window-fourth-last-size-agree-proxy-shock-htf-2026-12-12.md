# quote-close-step-half-window-fourth-last-size-agree-proxy-shock-htf — Track 2 Q2IC

整理時間：2026-12-12 20:37（香港時間 UTC+8）  
Worker：local desk seal DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2ic-quote-close-step-half-window-fourth-last-size-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. The local desk ran the screen and the seal.  
Local prescreen admitted 4/6. Full 24 opened. Pass 2/24 below 0.611%/day. Do not merge.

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
- Not sealed close half-window bin agreement：that screen scores 1 on period-4, period-6, period-8, period-12, period-2, a straight line, the static parabola, two equal tones, and the mixed window, and 0 on the flat window. This series scores 0 on period-4, period-2, the straight line, and the static parabola.
- Not sealed close-path tortuosity：the local sealed reprint is continuous. Period-4 ≈0.9565, period-6 ≈0.8750, period-8 ≈0.8611, period-12 ≈0.8367, period-2 ≈0.9565, straight line = 0.16, static parabola ≈0.8627, two equal tones ≈0.8194, mixed window ≈0.8866, flat = 0. This series scores 0 on period-4, period-2, the straight line, and the static parabola, so those windows still separate the series.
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
Cloud screen did not run and is not the seal. The local desk ran the screen.
Identity recheck cleared before the screen. Handed live series matches the handoff definition, maxdiff 0 on EURUSD n=8318 and on XAUUSD n=8315. Strategy level matches the rebuilt rolling level, maxdiff 0. Kept sealed #1191, #1189, #1187, #1185, #1183, #1180, #1176, #1171, close half-window bin agreement, and close-path tortuosity series match those sealed modules, maxdiff 0. Geometry assert GEOM_OK. Identity reprint matches the handoff: period-4 = 0, period-6 = 1, period-8 = 1, period-12 = 1, period-2 = 0, straight line = 0, static parabola = 0, two equal tones = 0, flat = 0, mixed window = 1.
Two equal tones score 0 here and 1 on sealed #1191. Period-8 and period-12 score 1 on both, so those windows do not separate them. Period-4, period-2, a straight line, and two equal tones score 0 here and 1 on sealed #1189. Period-6 and period-12 score 1 here and 0 on sealed #1187. Period-6, period-8, and period-12 score 1 here and 0 on sealed #1185. Period-4 and period-2 score 0 here and 1 on sealed #1183, and period-8 scores 1 here and 0 on sealed #1183. Period-12 scores 1 here and 1 on sealed #1183, so that window does not separate them. Period-4, period-2, a straight line, and two equal tones score 0 here and 1 on sealed #1180, and period-6 scores 1 here and 0 on sealed #1180. Period-8 scores 1 here and 0 on sealed #1176. Two equal tones score 0 here and 1 on sealed #1176. Period-4, period-2, the straight line, and the static parabola score 0 here and 1 on sealed close half-window bin agreement. Those same windows score 0 here, while sealed close-path tortuosity is not 0. Period-4, period-2, and a straight line score 0 here and 1 on held last-step sign agreement. Period-6 and period-8 score 1 here and 0 on that held series. The mixed window scores 1 on this series and on the sealed binary neighbors, so that window does not separate them. The named separating windows still separate the series.

Geometry reprint on the handoff bins path, bins 2 through 5: early = 0.6625, late ≈0.333333, std ≈0.499684, n=394. Versus sealed #1171 mean abs ≈0.241117, Spearman ≈0.541361, inversion ≈0.067619. Versus sealed #1191 ≈0.266497 / 0.468695 / 0.109128. Versus sealed #1173 ≈0.276650 / 0.446107 / 0.131001. Versus sealed #1176 ≈0.286802 / 0.425573 / 0.139672. Versus sealed #1189 ≈0.373096 / 0.262443 / 0.251161. Versus sealed close half-window bin agreement ≈0.383249 / 0.245112 / 0.250250. Versus sealed #1183 ≈0.375635 / 0.316550 / 0.164541. Versus sealed #1185 ≈0.482234 / 0.034314 / 0.457994. Versus sealed close-path tortuosity ≈0.516899 / 0.028725 / 0.480783. Versus sealed #1180 ≈0.527919 / −0.070970 / 0.563250. Versus sealed #1187 ≈0.576142 / −0.153951 / 0.640965. Versus held last-step sign agreement ≈0.576142 / −0.153951 / 0.637406. Complements stayed inside the gates. GEOM_HOLDS []. Mean abs stayed at or above 0.20. Spearman and inversion stayed inside the rescale gate.

Rolling level, local H1 resample min_children=4. Seed 1193. EURUSD n=8272 median ≈0.482639 std ≈0.024981 IQR ≈0.022569 near-median ≈0.466755. XAUUSD n=8269 median ≈0.482639 std ≈0.022221 IQR ≈0.022569 near-median ≈0.459185. Nearly constant did not fire. Both IQRs stayed above 0.02.

Raw live series and rolling level were rechecked against sealed #1191, #1189, #1187, #1185, #1183, #1180, #1176, #1171, close half-window bin agreement, close-path tortuosity, held last-step sign agreement, and the other sealed quote series, including complements. Hold if |Spearman| ≥0.995 or pair inversion ≤0.01 or ≥0.99. RAW_HOLDS []. NEIGHBOR_HOLDS []. The monotonic rescale hold did not fire.
- Raw EURUSD versus sealed #1191 Spearman ≈0.004731 inversion ≈0.484300. Versus #1189 ≈0.008012 / 0.487060. Versus #1187 ≈0.002894 / 0.485799. Versus #1185 ≈0.100796 / 0.390326. Versus #1183 ≈0.000227 / 0.503337. Versus #1180 ≈0.011127 / 0.486497. Versus #1176 ≈0.013960 / 0.486459. Versus #1171 ≈−0.008085 / 0.499277. Versus close half-window bin ≈−0.009610 / 0.505241. Versus close-path tortuosity ≈0.005580 / 0.491353. Versus held last-step ≈−0.001253 / 0.483011.
- Raw XAUUSD versus sealed #1191 ≈−0.010779 / 0.499498. Versus #1189 ≈0.011596 / 0.495075. Versus #1187 ≈−0.003299 / 0.498678. Versus #1185 ≈0.089311 / 0.418960. Versus #1183 ≈0.020182 / 0.474176. Versus #1180 ≈−0.006049 / 0.516340. Versus #1176 ≈0.006322 / 0.495236. Versus #1171 ≈0.023471 / 0.484019. Versus close half-window bin ≈0.007065 / 0.493843. Versus close-path tortuosity ≈−0.002446 / 0.505944. Versus held last-step ≈0.009616 / 0.498193.
- Rolling level EURUSD versus #1191 ≈0.032754 / 0.491338. Versus #1189 ≈0.063223 / 0.476405. Versus #1187 ≈0.873708 / 0.133987. Versus #1185 ≈0.938764 / 0.089469. Versus #1183 ≈−0.044653 / 0.512781. Versus #1180 ≈0.032159 / 0.484079. Versus #1176 ≈0.815001 / 0.171278. Versus #1171 ≈−0.005782 / 0.505343. Versus close half-window bin ≈0.001346 / 0.508840. Versus close-path tortuosity ≈0.064919 / 0.485088.
- Rolling level XAUUSD versus #1191 ≈0.132313 / 0.453963. Versus #1189 ≈−0.041965 / 0.511861. Versus #1187 ≈0.874998 / 0.137388. Versus #1185 ≈0.940509 / 0.091597. Versus #1183 ≈−0.002846 / 0.500485. Versus #1180 ≈−0.049691 / 0.521010. Versus #1176 ≈0.814179 / 0.175528. Versus #1171 ≈−0.000135 / 0.501361. Versus close half-window bin ≈−0.010913 / 0.507107. Versus close-path tortuosity ≈−0.005674 / 0.503945.
- Rolling-level mean abs is recorded and is not the local Spearman gate. EURUSD rolling-level mean abs versus #1185 ≈0.005193. XAUUSD rolling-level mean abs versus #1185 ≈0.005062. Those Spearman and inversion figures stayed inside the rescale gate. The largest rolling-level |Spearman| is ≈0.940509 versus sealed #1185, and the inversion closest to a hold is ≈0.089469 versus sealed #1185. Both stay inside the hold cuts. Raw live-series mean abs versus the named sealed neighbors stayed above 0.40 on both books.

Local prescreen hits **4／6**. EURUSD H1 Fail n_is=62 e_is=+0.2421 e_oos=−0.1678；Clear n_is=4 e_is=−1.1600 e_oos=+0.8400；Both n_is=62 e_is=+0.2421 e_oos=−0.1678. XAUUSD H1 Fail n_is=79 e_is=+0.0005 e_oos=+0.0077；Clear n_is=2 e_is=−0.3239 e_oos=−1.0495；Both n_is=79 e_is=+0.0005 e_oos=+0.0077. EURUSD Fail, EURUSD Both, XAUUSD Fail, and XAUUSD Both have n_is≥50 and e_is>0. Full 24 opened on the standing hit rule.

Status：`THICK_EDGE_QCSHWFLSAHTF_PASS_BELOW_0P61` **2／24**. Best passer proxy ≈**0.0333%/day** on `XAUUSD-QCSHWFLSAHTF-H4-QcshwflsaFail-L12-M1-R18-TS18`, n_is=107, e_is=+0.1505, e_oos=+0.1000, proxy 0.00033325576764573335. The same proxy also passed on `XAUUSD-QCSHWFLSAHTF-H4-QcshwflsaBoth-L12-M1-R18-TS18`, n_is=108, e_is=+0.1566, e_oos=+0.1000. Neither cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_qcshwflsa_seal_run.log`. Local recheck log `research/evidence/_qcshwflsa_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_quote_close_step_half_window_fourth_last_size_agree_proxy_shock_htf_2026_12_12/`. Public bars were not downloaded.

Runner next family, not opened：`next-class-chosen-at-seal`. Fifth-last size-change agreement identity reprints sealed #1185 and stays closed. Open-end magnitude agreement, first-size, and early-size stay unopened. No second class. #1191 stays sealed. #1189 stays sealed. #1187 stays sealed. #1185 stays sealed. #1183 stays sealed. #1180 stays sealed. #1176 stays sealed. #1128 stays held. Pop stays held. Last-step sign, run-length, and sign-run stay held.

Local seal commit f53dec52e8bfb04f842effa89e7ae6df3892cbfe. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen did not run. Fifth-last, open-end magnitude, first-size, and early-size stay unopened.
