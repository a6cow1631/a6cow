# quote-close-step-half-window-third-last-change-magnitude-agree-proxy-shock-htf — Track 2 Q2IJ

整理時間：2026-12-12 21:47（香港時間 UTC+8）  
Branch：`cursor/q2ij-quote-close-step-half-window-third-last-change-magnitude-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local desk seal PRESCREEN_FAIL 0/6.  
Do not merge.

## 上游
- #1205 QCSHWFLSCMA：local seal `THICK_EDGE_QCSHWFLSCMAHTF_ZERO_FAMILY_EXHAUSTED` 0/24 after local prescreen 1/6. Best nonpass ≈0.0814%/day, e_is negative, below 0.611%/day, not admitted. Seal `572680acb038e9256f3cf37fcbf933ea917c7fb4`
- Accepted head `2d02230f259d621ead6238c1bfd080cafb6361bd`.
- This tip merge-base equals that accepted head.
- #1205 stays sealed. Do not replace #1205. Do not reopen fourth-last size-change magnitude agreement.
- #1203 stays sealed. Do not reopen mid-to-last size-change magnitude agreement.
- #1201 stays sealed. Do not reopen mid size-change magnitude agreement.
- #1199 stays sealed. Do not reopen second-last size-change magnitude agreement.
- #1197 stays sealed. Do not reopen last-step size-change magnitude agreement.
- #1195 stays sealed. Do not reopen open-end magnitude agreement.
- #1193 stays sealed. Do not reopen fourth-last size agreement. This tip is third-last size-change magnitude agreement, not that size agreement.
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
- Third-last size-change agreement stays held. It reprints sealed #1176. This tip is the magnitude of that change, not that sign agreement.
- Fifth-last size-change agreement stays closed. It reprints sealed #1185.
- Sixth-last reprints sealed #1193. Seventh-last and ninth-last reprint sealed #1176. Eighth-last reprints sealed #1187. Tenth-last reprints sealed #1191.
- First-size reprints sealed #1191 and stays unopened. Early-size reprints sealed #1176 and stays unopened.
- Early size-change magnitude reprints sealed #1197 and stays unopened.
- First-to-mid size-change magnitude has the same identity vector as sealed #1199 and stays unopened.
- The fourth-last step-magnitude reprint matches sealed #1180 and stays closed. That reprint is the size class, not a change-magnitude class.
- Pop stays held. Floor-isolation and order stay held.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half measures the absolute size of the change from absolute close step index 7 to absolute close step index 8. For the first half that magnitude is `abs(abs(close[9] − close[8]) − abs(close[8] − close[7]))`. For the last half it is `abs(abs(close[21] − close[20]) − abs(close[20] − close[19]))`.
- A window whose larger third-last change magnitude is at most 1e-12 scores 0. Otherwise the live series is 1 when the two magnitudes differ by at most one quarter of the larger magnitude, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwtlscma_z_level` calls `quote_close_step_half_window_third_last_change_magnitude_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 0, period-6 sine = 1, period-8 sine = 0, period-12 sine = 1, period-2 alternation = 0, straight line = 0, static parabola = 1, two equal tones = 1, zero-variance = 0. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 1.
- The identity vector matches sealed #1197. That match is not the hold. Desk live H1 maxdiff versus sealed #1197 is 1 on EURUSD and 1 on XAUUSD. Finite bars EURUSD 8318, XAUUSD 8315. The live series does not reprint sealed #1197, #1199, #1201, #1203, or #1205. Maxdiff is 1 on both books versus each of those series.
- Not sealed #1203：two equal tones score 1 here and 0 on #1203. Identity distance 0.1.
- Not sealed #1195：period-8 scores 0 here and 1 on #1195. Identity distance 0.1.
- Not sealed #1176：the static parabola scores 1 here and 0 on #1176. Identity distance 0.1.
- Not sealed #1191：the static parabola scores 1 here and 0 on #1191. Identity distance 0.2.
- Not sealed #1205：period-8 scores 0 here and 1 on #1205. Two equal tones score 1 here and 0 on #1205. Identity distance 0.2.
- Not sealed #1193：period-8 scores 0 here and 1 on #1193. The static parabola scores 1 here and 0 on #1193. Two equal tones score 1 here and 0 on #1193. Identity distance 0.3.
- Not sealed #1201：period-6 and period-12 score 1 here and 0 on #1201. Two equal tones score 1 here and 0 on #1201. Identity distance 0.3.
- Not sealed #1199：period-6 and period-12 score 1 here and 0 on #1199. Period-8 scores 0 here and 1 on #1199. Identity distance 0.3.
- Held last-step sign agreement, scored on the same padded window, is 1 on period-4, period-12, period-2, and the straight line, and 0 on period-6, period-8, and the static parabola. Identity distance versus that held series is 0.5.
- Modes：QcshwtlscmaFail／QcshwtlscmaClear／QcshwtlscmaBoth
- Geometry assert：GEOM_OK when the handed module matches the scan. Early = 0.675, late = 0.175, std ≈0.4879. Early closes follow a period-12 sine, amplitude 0.020. Late closes follow the hash clock, seed 3 and scale 0.008. The hash clock does not consume a generator. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs. A monotonic rescale is held when |Spearman| ≥ 0.995, or pair inversion ≤ 0.01 or ≥ 0.99.

## Geometry vs neighbors
- Versus sealed #1203 mid-to-last size-change magnitude agreement, mean abs ≈0.2563, Spearman ≈0.5064, inversion ≈0.0845.
- Versus sealed #1180 absolute last-step size agreement, mean abs ≈0.2843, Spearman ≈0.4366, inversion ≈0.1257.
- Versus sealed #1166 sign-change agreement, mean abs ≈0.3223, Spearman ≈0.3596, inversion ≈0.1746.
- Versus sealed #1191 open-end size agreement, mean abs ≈0.3249, Spearman ≈0.4051, inversion ≈0.1272.
- Versus sealed #1195 open-end magnitude agreement, mean abs ≈0.3426, Spearman ≈0.3757, inversion ≈0.1446.
- Versus sealed #1189 last-two absolute-size agreement, mean abs ≈0.3503, Spearman ≈0.3326, inversion ≈0.1869.
- Versus sealed #1171 largest-step side agreement, mean abs ≈0.3756, Spearman ≈0.3339, inversion ≈0.1648.
- Versus sealed close-step half-window bin agreement, mean abs ≈0.4010, Spearman ≈0.2931, inversion ≈0.1941.
- Versus sealed #1187 second-last size agreement, mean abs ≈0.4670, Spearman ≈0.0396, inversion ≈0.4593.
- Versus sealed close half-window bin agreement, mean abs ≈0.4695, Spearman ≈0.2352, inversion ≈0.1986.
- Versus sealed #1193 fourth-last size agreement, mean abs ≈0.4721, Spearman ≈0.0313, inversion ≈0.4678.
- Versus sealed #1183 tercile agreement, mean abs ≈0.4721, Spearman ≈0.1810, inversion ≈0.2889.
- Versus sealed #1205 fourth-last size-change magnitude agreement, mean abs ≈0.4848, Spearman ≈−0.0169, inversion ≈0.5177.
- Versus sealed #1199 second-last size-change magnitude agreement, mean abs ≈0.4848, Spearman ≈−0.0192, inversion ≈0.5203.
- Versus sealed #1197 last-step size-change magnitude agreement, mean abs ≈0.4873, Spearman ≈−0.0234, inversion ≈0.5246.
- Versus sealed #1201 mid size-change magnitude agreement, mean abs ≈0.4898, Spearman ≈−0.0275, inversion ≈0.5289.
- Versus sealed #1173 displacement-sign agreement, mean abs = 0.5, Spearman ≈0.1912, inversion ≈0.2325.
- Versus sealed #1185 mid-size agreement, mean abs ≈0.5279, Spearman ≈−0.0839, inversion ≈0.5863.
- Versus sealed #1176 last-step size-change agreement, mean abs ≈0.5279, Spearman ≈−0.0863, inversion ≈0.5889.
- Versus sealed close-path tortuosity, mean abs ≈0.5890, Spearman ≈0.4705, inversion ≈0.1774.
- Versus held last-step sign agreement, mean abs ≈0.5635, Spearman ≈0.0217, inversion ≈0.4703.
- 108 compared screens on the handed module, excluding the live series, including sealed #1205, sealed #1203, sealed #1201, sealed #1199, sealed #1197, sealed #1195, sealed #1193, sealed #1191, sealed #1189, sealed #1187, sealed #1185, sealed #1183, sealed #1180, sealed #1176, sealed close half-window bin agreement, and sealed close-path tortuosity. No compared screen has mean abs below 0.20. No complement has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99. The largest absolute Spearman is ≈0.5092 versus sealed absolute step-change size persistence. The inversion closest to a hold is ≈0.0845 versus sealed #1203. Both stay inside the hold cuts. The monotonic rescale hold does not fire.
- The handed sealed #1205, #1203, #1201, #1199, #1197, #1195, #1193, #1191, #1189, #1187, #1185, #1183, #1180, and #1176 series match those sealed modules on the geometry path, maxdiff 0, n=394. The handed live series matches the handoff definition on that path, maxdiff 0, n=394.
- Twenty named paths cleared geometry. Three survived the neighbor holds. The handed path is hash period-12 amp 0.020 seed 3, because it has the widest nearest mean abs, ≈0.2563 versus sealed #1203. The other survivors are hash period-6 amp 0.020 seed 3, nearest mean abs ≈0.2437, and hash period-12 amp 0.010 seed 3, nearest mean abs ≈0.2462. Both narrower margins stay versus sealed #1203.

## Screen
Cloud screen did not run and is not the seal. The local desk screen is the screen of record.

Geometry reprint early = 0.675, late = 0.175, std ≈0.487944, n=394. GEOM_OK. Late stayed below 0.35. Handed live series matches the handoff definition, maxdiff 0. Versus sealed #1203 mid-to-last size-change magnitude agreement, local mean abs ≈0.256345, Spearman ≈0.506397, inversion ≈0.086806. Local nearest mean abs stayed at or above 0.20. Versus sealed #1180 mean abs ≈0.284264. Versus sealed #1205 mean abs ≈0.484772. Versus sealed #1197 mean abs ≈0.487310. GEOM_HOLDS []. H1 EURUSD n=8344 and XAUUSD n=8341. Rolling level is not nearly constant. RAW_HOLDS []. NEIGHBOR_HOLDS []. Closest book rolling-level Spearman ≈0.985366 versus sealed #1199 on EURUSD, still below 0.995, inversion ≈0.043890. Local H1 resample `min_children=4`. H4 `min_children=8`. Local inversion seed 1207. Live H1 series does not reprint sealed #1197, #1199, #1201, #1203, or #1205, maxdiff 1 on both books. Identity vector matches sealed #1197. That match is not the hold.

Local prescreen hits **0／6**. EURUSD H1 Fail n_is=88 e_is=−0.1770 e_oos=−0.0216；Clear n_is=53 e_is=−0.2648 e_oos=−0.1484；Both n_is=90 e_is=−0.1184 e_oos=−0.0291. XAUUSD H1 Fail n_is=108 e_is=−0.2253 e_oos=+0.0516；Clear n_is=58 e_is=−0.0085 e_oos=+0.2197；Both n_is=109 e_is=−0.1949 e_oos=+0.0603. No cell has n_is≥50 and e_is>0. Full 24 stayed closed.

Status：`THICK_EDGE_QCSHWTLSCMAHTF_PRQCSHWTLSCMASEEN_FAIL` **0／6**. Best nonpass proxy ≈**0.0334%/day** on `XAUUSD-QCSHWTLSCMAHTF-H1-QcshwtlscmaClear-L24-M2-R48-TS48`, n_is=58, e_is=−0.008538, e_oos=+0.219685, proxy 0.00033396897208438003, not admitted. No cell cleared the hard screen. Any admit below 0.611%/day is rejected. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_qcshwtlscma_seal_run.log`. Local recheck log `research/evidence/_qcshwtlscma_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_quote_close_step_half_window_third_last_change_magnitude_agree_proxy_shock_htf_2026_12_12/`. Public bars were not downloaded.

Runner next family, not opened：`next-class-chosen-at-seal`. This tip does not name the next class. No class after third-last size-change magnitude agreement is opened from this tip. Fifth-last through tenth-last size-change agreement, first-size, early-size, first-to-mid size-change, early size-change, last-step sign, run-length, and sign-run stay closed. No second class. #1205 stays sealed. #1203 stays sealed. #1201 stays sealed. #1193 stays sealed. #1128 stays held. Pop stays held. Floor-isolation and order stay held.

Local seal commit 4db0443560ae97ced72a5eb2da603184c718b127. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen did not run. The next class stays unopened.
