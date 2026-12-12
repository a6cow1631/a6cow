# quote-close-step-half-window-mid-change-magnitude-agree-proxy-shock-htf — Track 2 Q2IG

整理時間：2026-12-12 21:18（香港時間 UTC+8）  
Branch：`cursor/q2ig-quote-close-step-half-window-mid-change-magnitude-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local prescreen admitted 1/6. Full 24 opened. Pass 0/24.  
Do not merge.

## 上游
- #1199 QCSHWSLSCMA：local seal `THICK_EDGE_QCSHWSLSCMAHTF_ZERO_FAMILY_EXHAUSTED` 0/24 after local prescreen 1/6. Best nonpass ≈0.0957%/day, below 0.611%/day, not admitted. Seal `54b4fef4859fde7beeb44eb92015bbd4207c75bf`
- Accepted head `b5b119f6399cbc0f59c5e3500654f4041a703917`.
- This tip merge-base equals that accepted head.
- #1199 stays sealed. Do not replace #1199. Do not reopen second-last size-change magnitude agreement.
- #1197 stays sealed. Do not reopen last-step size-change magnitude agreement.
- #1195 stays sealed. Do not reopen open-end magnitude agreement.
- #1193 stays sealed. Do not reopen fourth-last size agreement.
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
- Sixth-last reprints sealed #1193. Seventh-last and ninth-last reprint sealed #1176. Eighth-last reprints sealed #1187. Tenth-last reprints sealed #1191.
- First-size reprints sealed #1191 and stays unopened. Early-size reprints sealed #1176 and stays unopened.
- Early size-change magnitude reprints sealed #1197 and stays unopened.
- First-to-mid size-change magnitude has the same identity vector as sealed #1199 and stays unopened.
- Pop stays held. Floor-isolation and order stay held.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half measures the absolute size of the change from absolute close step index 5 to absolute close step index 6. For the first half that magnitude is `abs(abs(close[7] − close[6]) − abs(close[6] − close[5]))`. For the last half it is `abs(abs(close[19] − close[18]) − abs(close[18] − close[17]))`.
- A window whose larger mid change magnitude is at most 1e-12 scores 0. Otherwise the live series is 1 when the two magnitudes differ by at most one quarter of the larger magnitude, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwmscma_z_level` calls `quote_close_step_half_window_mid_change_magnitude_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 0, period-6 sine = 0, period-8 sine = 0, period-12 sine = 0, period-2 alternation = 0, straight line = 0, static parabola = 1, two equal tones = 0, zero-variance = 0. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 1.
- Not sealed #1185：the static parabola scores 1 here and 0 on #1185. Identity distance 0.1.
- Not sealed #1199：period-8 and two equal tones score 0 here and 1 on #1199. Identity distance 0.2.
- Not sealed #1187：period-8 and two equal tones score 0 here and 1 on #1187. The static parabola scores 1 here and 0 on #1187. Identity distance 0.3.
- Not sealed #1197：period-6, period-12, and two equal tones score 0 here and 1 on #1197. Identity distance 0.3.
- Not sealed #1176：period-6, period-12, and two equal tones score 0 here and 1 on #1176. The static parabola scores 1 here and 0 on #1176. Identity distance 0.4.
- Not sealed #1195：period-6, period-8, period-12, and two equal tones score 0 here and 1 on #1195. Identity distance 0.4.
- Not sealed #1193：period-6, period-8, and period-12 score 0 here and 1 on #1193. The static parabola scores 1 here and 0 on #1193. Identity distance 0.4.
- Not sealed #1191：period-6, period-8, period-12, and two equal tones score 0 here and 1 on #1191. The static parabola scores 1 here and 0 on #1191. Identity distance 0.5.
- Not sealed #1183：period-4, period-6, period-12, period-2, and two equal tones score 0 here and 1 on #1183. The static parabola scores 1 here and 0 on #1183. Identity distance 0.6.
- Not sealed #1180：period-4, period-8, period-12, period-2, a straight line, and two equal tones score 0 here and 1 on #1180. The static parabola scores 1 here and 0 on #1180. Identity distance 0.7.
- Not sealed #1189：period-4, period-6, period-8, period-12, period-2, a straight line, and two equal tones score 0 here and 1 on #1189. The static parabola scores 1 here and 0 on #1189. Identity distance 0.8.
- Not sealed close half-window bin agreement：that screen scores 1 on period-4, period-6, period-8, period-12, period-2, the straight line, the static parabola, and two equal tones. This series scores 0 on period-4, period-6, period-8, period-12, period-2, the straight line, and two equal tones.
- Not sealed close-path tortuosity：the identity reprint scores 1 on period-4, period-6, period-8, period-12, period-2, the straight line, the static parabola, and two equal tones. This series scores 0 on period-4, period-6, period-8, period-12, period-2, the straight line, and two equal tones.
- Held last-step sign agreement, scored on the same padded window, is 1 on period-4, period-12, period-2, and the straight line, and 0 on period-6, period-8, and the static parabola. This series scores the opposite on period-4, period-12, period-2, the straight line, and the static parabola. Identity distance 0.6.
- Modes：QcshwmscmaFail／QcshwmscmaClear／QcshwmscmaBoth
- Geometry assert：GEOM_OK when the handed module matches the scan. Early = 0.6625, late = 0.175, std ≈0.4891. Early closes follow a period-12 sine, amplitude 0.010. Late closes follow the hash clock, seed 17 and scale 0.008. The hash clock does not consume a generator. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs. A monotonic rescale is held when |Spearman| ≥ 0.995, or pair inversion ≤ 0.01 or ≥ 0.99.

## Geometry vs neighbors
- Versus sealed #1199 second-last size-change magnitude agreement, mean abs ≈0.2005, Spearman ≈0.5804, inversion ≈0.0633.
- Versus sealed #1187 second-last size agreement, mean abs ≈0.2208, Spearman ≈0.5956, inversion ≈0.0394.
- Versus sealed #1166 sign-change agreement, mean abs ≈0.2919, Spearman ≈0.4193, inversion ≈0.1369.
- Versus sealed #1180 absolute last-step size agreement, mean abs ≈0.3401, Spearman ≈0.3417, inversion ≈0.1837.
- Versus sealed close half-window bin agreement, mean abs ≈0.3401, Spearman ≈0.3826, inversion ≈0.1389.
- Versus sealed #1183 tercile agreement, mean abs ≈0.3452, Spearman ≈0.3720, inversion ≈0.1467.
- Versus sealed #1185 mid-size agreement, mean abs ≈0.3503, Spearman ≈0.3308, inversion ≈0.1892.
- Versus sealed #1195 open-end magnitude agreement, mean abs ≈0.4036, Spearman ≈0.2455, inversion ≈0.2532.
- Versus sealed #1171 largest-step side agreement, mean abs ≈0.4112, Spearman ≈0.2701, inversion ≈0.2153.
- Versus sealed #1197 last-step size-change magnitude agreement, mean abs ≈0.4289, Spearman ≈0.1023, inversion ≈0.3950.
- Versus sealed #1191 open-end size agreement, mean abs ≈0.4467, Spearman ≈0.1754, inversion ≈0.3150.
- Versus sealed #1173 displacement-sign agreement, mean abs ≈0.4518, Spearman ≈0.2551, inversion ≈0.1878.
- Versus sealed #1189 last-two absolute-size agreement, mean abs ≈0.4645, Spearman ≈0.1471, inversion ≈0.3417.
- Versus sealed #1193 fourth-last size agreement, mean abs ≈0.5838, Spearman ≈−0.1494, inversion ≈0.6493.
- Versus sealed #1176 last-step size-change agreement, mean abs ≈0.5939, Spearman ≈−0.1703, inversion ≈0.6689.
- Versus sealed close-path tortuosity, mean abs ≈0.5941, Spearman ≈0.3748, inversion ≈0.2455.
- Versus held last-step sign agreement, mean abs ≈0.5051, Spearman ≈0.1731, inversion ≈0.2560.
- 105 compared screens on the handed module, excluding the live series, including sealed #1199, sealed #1197, sealed #1195, sealed #1193, sealed #1191, sealed #1189, sealed #1187, sealed #1185, sealed #1183, sealed #1180, sealed #1176, sealed close half-window bin agreement, and sealed close-path tortuosity. No compared screen has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99. The largest absolute Spearman is ≈0.5956 versus sealed #1187. The inversion closest to a hold is ≈0.0394 versus sealed #1187. Both stay inside the hold cuts. The monotonic rescale hold does not fire.
- The handed sealed #1199, #1197, #1195, #1193, #1191, #1189, #1187, #1185, #1183, #1180, and #1176 series match those sealed modules on the geometry path, maxdiff 0, n=394. The handed live series matches the handoff definition on that path, maxdiff 0, n=394.
- This hash path is the only named survivor. Period-4 paths fail geometry. Period-6 paths clear geometry and stay inside the mean-abs hold versus sealed #1180 or sealed #1199. Other period-12 paths clear geometry and stay inside the mean-abs hold versus sealed #1199. Both bins period-12 paths also trip the inversion hold versus sealed #1195. Hash period-6 seed 3 and both hash period-12 seed 3 paths trip the inversion hold.

## Screen
Cloud screen did not run and is not the seal. The local desk screen is the screen of record.

Geometry reprint early = 0.6625, late = 0.175, std ≈0.489051, n=394. GEOM_OK. Late stayed below 0.35. Versus sealed #1199 mean abs ≈0.200508, Spearman ≈0.580373, inversion ≈0.063377. Versus sealed #1187 mean abs ≈0.220812, Spearman ≈0.595555, inversion ≈0.038836. Versus sealed #1185 mean abs ≈0.350254, Spearman ≈0.330764, inversion ≈0.189492. GEOM_HOLDS []. H1 EURUSD n=8344 and XAUUSD n=8341. Handed live series matches the handoff definition, maxdiff 0. Rolling level is not nearly constant. RAW_HOLDS []. NEIGHBOR_HOLDS []. Rolling-level Spearman versus sealed #1199 is ≈0.948226 on EURUSD and ≈0.936793 on XAUUSD. Both stay below the 0.995 hold. Local H1 resample `min_children=4`. H4 `min_children=8`.

Local prescreen hits **1／6**. EURUSD H1 Fail n_is=88 e_is=−0.0667 e_oos=+0.0402；Clear n_is=53 e_is=−0.1912 e_oos=−0.3585；Both n_is=90 e_is=−0.0734 e_oos=+0.0980. XAUUSD H1 Fail n_is=108 e_is=−0.1443 e_oos=+0.1031；Clear n_is=58 e_is=+0.1787 e_oos=−0.0541；Both n_is=109 e_is=−0.1158 e_oos=+0.0535. XAUUSD Clear has n_is≥50 and e_is>0. Full 24 opened on the standing hit rule. The admitted cell then failed the hard screen on n_is<100, e_oos≤0, and OOS decay.

Status：`THICK_EDGE_QCSHWMSCMAHTF_ZERO_FAMILY_EXHAUSTED` **0／24**. Best nonpass proxy ≈**0.1410%/day** on `EURUSD-QCSHWMSCMAHTF-H4-QcshwmscmaFail-L12-M1-R18-TS18`, n_is=147, e_is=−0.2537, e_oos=+0.2878, proxy 0.0014102273572536286, not admitted. No cell cleared the hard screen. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_qcshwmscma_seal_run.log`. Local recheck log `research/evidence/_qcshwmscma_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_quote_close_step_half_window_mid_change_magnitude_agree_proxy_shock_htf_2026_12_12/`. Public bars were not downloaded.

Runner next family, not opened：`next-class-chosen-at-seal`. This tip does not name the next class. No class after mid size-change magnitude agreement is opened from this tip. Fourth-last size-change magnitude and mid-to-last size-change magnitude stay unopened. First-to-mid size-change magnitude has the same identity vector as sealed #1199 and stays unopened. Early size-change magnitude reprints sealed #1197 and stays unopened. Fifth-last through tenth-last size-change agreement, first-size, and early-size stay closed. No second class. #1199 stays sealed. #1197 stays sealed. #1187 stays sealed. #1185 stays sealed. #1128 stays held. Pop stays held. Floor-isolation and order stay held.

Local seal commit 162256521055dcbaa04be35eeeab68f820c53755. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen did not run. The next class stays unopened.
