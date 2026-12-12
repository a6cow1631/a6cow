# quote-close-step-half-window-second-last-change-magnitude-agree-proxy-shock-htf — Track 2 Q2IF

整理時間：2026-12-12 21:10（香港時間 UTC+8）  
Worker：local desk seal DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2if-quote-close-step-half-window-second-last-change-magnitude-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. The local desk ran the screen and the seal.  
Local prescreen admitted 1/6. Full 24 opened. Pass 0/24. Do not merge.

## 上游
- #1197 QCSHWLSCMA：local seal `THICK_EDGE_QCSHWLSCMAHTF_ZERO_FAMILY_EXHAUSTED` 0/24 after local prescreen 1/6. Best nonpass ≈0.0548%/day, below 0.611%/day, not admitted. Seal `d446311c500b00649440b1dae9d130982ee9c018`
- Accepted head `a06200be6d7aad4b3cfce7e869965832b10c83ea`.
- This tip merge-base equals that accepted head.
- #1197 stays sealed. Do not replace #1197. Do not reopen last-step size-change magnitude agreement.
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
- Pop stays held. Floor-isolation and order stay held.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half measures the absolute size of the change from the absolute close step before its second-last step to its second-last absolute close step. For the first half that magnitude is `abs(abs(close[10] − close[9]) − abs(close[9] − close[8]))`. For the last half it is `abs(abs(close[22] − close[21]) − abs(close[21] − close[20]))`.
- A window whose larger second-last change magnitude is at most 1e-12 scores 0. Otherwise the live series is 1 when the two magnitudes differ by at most one quarter of the larger magnitude, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwslscma_z_level` calls `quote_close_step_half_window_second_last_change_magnitude_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 0, period-6 sine = 0, period-8 sine = 1, period-12 sine = 0, period-2 alternation = 0, straight line = 0, static parabola = 1, two equal tones = 1, zero-variance = 0. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 1.
- Not sealed #1187：the static parabola scores 1 here and 0 on #1187.
- Not sealed #1197：period-6 and period-12 score 0 here and 1 on #1197. Period-8 scores 1 here and 0 on #1197.
- Not sealed #1195：period-6 and period-12 score 0 here and 1 on #1195.
- Not sealed #1191：period-6 and period-12 score 0 here and 1 on #1191. The static parabola scores 1 here and 0 on #1191.
- Not sealed #1193：period-6 and period-12 score 0 here and 1 on #1193. The static parabola and two equal tones score 1 here and 0 on #1193.
- Not sealed #1189：period-4, period-6, period-12, period-2, and a straight line score 0 here and 1 on #1189. The static parabola scores 1 here and 0 on #1189.
- Not sealed #1185：period-8, the static parabola, and two equal tones score 1 here and 0 on #1185.
- Not sealed #1183：period-4, period-6, period-12, and period-2 score 0 here and 1 on #1183. Period-8 and the static parabola score 1 here and 0 on #1183.
- Not sealed #1180：period-4, period-12, period-2, and a straight line score 0 here and 1 on #1180. The static parabola scores 1 here and 0 on #1180.
- Not sealed #1176：period-6 and period-12 score 0 here and 1 on #1176. Period-8 and the static parabola score 1 here and 0 on #1176.
- Not sealed close half-window bin agreement：that screen scores 1 on period-4, period-6, period-12, period-2, and the straight line. This series scores 0 on those windows.
- Not sealed close-path tortuosity：the identity reprint scores 1 on period-4, period-6, period-12, period-2, and the straight line. This series scores 0 on those windows.
- Held last-step sign agreement, scored on the same padded window, is 1 on period-4, period-12, period-2, and the straight line, and 0 on period-6, period-8, and the static parabola. This series scores the opposite on those windows.
- Modes：QcshwslscmaFail／QcshwslscmaClear／QcshwslscmaBoth
- Geometry assert：GEOM_OK when the handed module matches the scan. Early = 0.6625, late = 0.175, std ≈0.4911. Early closes follow a period-12 sine, amplitude 0.020. Late closes follow the white clock, seed 3 and scale 0.012. Only the late bars consume the generator. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs. A monotonic rescale is held when |Spearman| ≥ 0.995, or pair inversion ≤ 0.01 or ≥ 0.99.

## Geometry vs neighbors
- Versus sealed #1166 sign-change agreement, mean abs ≈0.2183, Spearman ≈0.5551, inversion ≈0.0731.
- Versus sealed #1187 second-last size agreement, mean abs ≈0.2589, Spearman ≈0.5221, inversion ≈0.0690.
- Versus sealed close half-window bin agreement, mean abs ≈0.2893, Spearman ≈0.4381, inversion ≈0.1229.
- Versus sealed #1195 open-end magnitude agreement, mean abs ≈0.2944, Spearman ≈0.4216, inversion ≈0.1348.
- Versus sealed #1185 mid-size agreement, mean abs ≈0.2970, Spearman ≈0.4451, inversion ≈0.1099.
- Versus sealed #1180 absolute last-step size agreement, mean abs ≈0.3046, Spearman ≈0.4115, inversion ≈0.1377.
- Versus sealed #1189 last-two absolute-size agreement, mean abs ≈0.3325, Spearman ≈0.3772, inversion ≈0.1521.
- Versus sealed #1183 tercile agreement, mean abs ≈0.3934, Spearman ≈0.3049, inversion ≈0.1833.
- Versus sealed #1171 largest-step side agreement, mean abs ≈0.3985, Spearman ≈0.3306, inversion ≈0.1377.
- Versus sealed #1173 displacement-sign agreement, mean abs ≈0.4137, Spearman ≈0.2997, inversion ≈0.1647.
- Versus sealed #1191 open-end size agreement, mean abs ≈0.4162, Spearman ≈0.2959, inversion ≈0.1673.
- Versus sealed #1197 last-step size-change magnitude agreement, mean abs ≈0.4822, Spearman ≈0.0003, inversion ≈0.4997.
- Versus sealed #1193 fourth-last size agreement, mean abs ≈0.5508, Spearman ≈−0.0770, inversion ≈0.5784.
- Versus sealed #1176 last-step size-change agreement, mean abs ≈0.5508, Spearman ≈−0.0770, inversion ≈0.5784.
- Versus sealed close-path tortuosity, mean abs ≈0.5796, Spearman ≈0.4182, inversion ≈0.2284.
- Versus held last-step sign agreement, mean abs ≈0.4442, Spearman ≈0.2192, inversion ≈0.2538.
- 104 compared screens on the handed module, excluding the live series, including sealed #1197, sealed #1195, sealed #1193, sealed #1191, sealed #1189, sealed #1187, sealed #1185, sealed #1183, sealed #1180, sealed #1176, sealed close half-window bin agreement, and sealed close-path tortuosity. No compared screen has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99. The largest absolute Spearman is ≈0.5551 versus sealed #1166. The inversion closest to a hold is ≈0.0690 versus sealed #1187. Both stay inside the hold cuts. The monotonic rescale hold does not fire.
- The handed sealed #1197, #1195, #1193, #1191, #1189, #1187, #1185, #1183, #1180, and #1176 series match those sealed modules on the geometry path, maxdiff 0, n=394. The handed live series matches the handoff definition on that path, maxdiff 0, n=394.
- This white path is tied with white period-12 amp 0.010 seed 3 for the widest nearest margin. Six other named paths also clear, all period-12. Period-4 and period-8 paths fail geometry. Period-6 paths clear geometry and stay inside the mean-abs hold versus sealed #1180. Bins period-6 stays inside the mean-abs hold versus held last-step sign agreement. Both bins period-12 paths clear geometry and stay inside the mean-abs hold versus sealed #1185, and they also trip the inversion hold. Hash period-12 seed 3 amp 0.020 trips the inversion hold versus sealed #1173.

## Screen
Cloud screen did not run and is not the seal. The local desk rechecked identity, geometry, and neighbors before the screen. SCREEN_OK. Identity reprint matches the handoff live scores. Period-8 scores 1 here and 0 on sealed #1197. The static parabola scores 1 here and 0 on sealed #1187. Local held last-step sign agreement scores period-8 = 0 and period-12 = 1 on the same padded window, matching the handoff held scores. Period-6 scores 0 on both this series and held last-step sign agreement. The live identity does not reprint the held series. Held last-step identity distance is not 0.

Geometry reprint early = 0.6625, late = 0.175, std ≈0.491102, n=394. GEOM_OK. Late stayed below 0.35. Versus sealed #1166 mean abs ≈0.218274, Spearman ≈0.555132, inversion ≈0.072237. Versus sealed #1187 mean abs ≈0.258883, Spearman ≈0.522106, inversion ≈0.064976. Versus sealed #1197 mean abs ≈0.482234, Spearman ≈0.000267, inversion ≈0.504232. GEOM_HOLDS []. H1 EURUSD n=8344 and XAUUSD n=8341. Handed live series matches the handoff definition, maxdiff 0. Rolling level is not nearly constant. RAW_HOLDS []. NEIGHBOR_HOLDS []. Rolling-level Spearman versus sealed #1197 is ≈0.985366 on EURUSD and ≈0.981603 on XAUUSD. Both stay below the 0.995 hold. Local H1 resample `min_children=4`. H4 `min_children=8`.

Local prescreen hits **1／6**. EURUSD H1 Fail n_is=88 e_is=−0.0687 e_oos=−0.1539；Clear n_is=53 e_is=−0.4616 e_oos=−0.3397；Both n_is=91 e_is=−0.0522 e_oos=−0.1573. XAUUSD H1 Fail n_is=108 e_is=−0.0980 e_oos=−0.0679；Clear n_is=58 e_is=+0.1499 e_oos=−0.0002；Both n_is=109 e_is=−0.1151 e_oos=−0.0708. XAUUSD Clear has n_is≥50 and e_is>0. Full 24 opened on the standing hit rule.

Status：`THICK_EDGE_QCSHWSLSCMAHTF_ZERO_FAMILY_EXHAUSTED` **0／24**. Best nonpass proxy ≈**0.0957%/day** on `XAUUSD-QCSHWSLSCMAHTF-H4-QcshwslscmaBoth-L12-M1-R18-TS18`, n_is=158, e_is=−0.1532, e_oos=+0.2020, proxy 0.0009567563641558372, not admitted. No cell cleared the hard screen. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_qcshwslscma_seal_run.log`. Local recheck log `research/evidence/_qcshwslscma_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_quote_close_step_half_window_second_last_change_magnitude_agree_proxy_shock_htf_2026_12_12/`. Public bars were not downloaded.

Runner next family, not opened：`next-class-chosen-at-seal`. This tip does not name the next class. Mid size-change magnitude agreement stays unopened. Its identity is distinct, nearest sealed #1185 distance 0.1. Geometry and neighbor gates for that following mechanism were not run. First-to-mid size-change magnitude has the same identity vector as this series and stays unopened. Early size-change magnitude reprints sealed #1197 and stays unopened. Fifth-last through tenth-last size-change agreement, first-size, and early-size stay closed. No second class. #1197 stays sealed. #1195 stays sealed. #1187 stays sealed. #1166 stays sealed. #1128 stays held. Pop stays held. Floor-isolation and order stay held.

Local seal commit 54b4fef4859fde7beeb44eb92015bbd4207c75bf. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen did not run. Mid size-change magnitude agreement stays unopened.
