# quote-close-step-half-window-last-two-absolute-size-agree-proxy-shock-htf — Track 2 Q2IA

整理時間：2026-12-12 20:14（香港時間 UTC+8）  
Worker：local desk seal DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2ia-quote-close-step-half-window-last-two-absolute-size-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. The local desk ran the screen and the seal.  
Local prescreen admitted 4/6. Full 24 opened. Pass 0/24. Do not merge.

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
Cloud screen did not run and is not the seal. The local desk ran the screen.
Identity recheck cleared before the screen. Handed live series matches the handoff definition, maxdiff 0 on EURUSD n=8318 and on XAUUSD n=8315. Strategy level matches the rebuilt rolling level, maxdiff 0. Kept sealed #1187, #1185, #1183, #1180, and #1176 series match those sealed modules, maxdiff 0. Geometry assert GEOM_OK. Identity reprint matches the handoff: period-4 = 1, period-6 = 1, period-8 = 1, period-12 = 1, period-2 = 1, straight line = 1, static parabola = 0, two equal tones = 1, flat = 0, mixed window = 1. Period-4, period-6, period-12, period-2, and a straight line score 1 here and 0 on sealed #1187. Period-4, period-6, period-8, period-12, period-2, a straight line, and two equal tones score 1 here and 0 on sealed #1185. Period-8 and a straight line score 1 here and 0 on sealed #1183. Period-6 scores 1 here and 0 on sealed #1180. Period-4, period-8, and period-2 score 1 here and 0 on sealed #1176. Period-6 and period-8 separate this series from held last-step sign agreement. The mixed window scores 1 on this series and on sealed #1187, #1185, #1183, #1180, and #1176, so that window does not separate them. The named separating windows still separate the series. The rescale hold is the identity stop.

Rolling level, local H1 resample min_children=4. EURUSD n=8272 median ≈0.2917 std ≈0.0977 IQR ≈0.1458 near-median ≈0.0649. XAUUSD n=8269 median ≈0.3368 std ≈0.0873 IQR ≈0.1285 near-median ≈0.0770. Nearly constant did not fire.

Raw live series and rolling level were rechecked against sealed #1187, sealed #1185, sealed #1183, sealed #1180, sealed #1176, held last-step sign agreement, and the other sealed quote series, including complements. Hold if |Spearman| ≥0.995 or pair inversion ≤0.01 or ≥0.99. RAW_HOLDS []. NEIGHBOR_HOLDS []. The monotonic rescale hold did not fire.
- Raw EURUSD versus held last-step sign agreement Spearman ≈0.0018 inversion ≈0.4988. Versus #1187 ≈0.0283 / 0.4575. Versus #1185 ≈−0.0204 / 0.5395. Versus #1183 ≈−0.0010 / 0.4893. Versus #1180 ≈0.3298 / 0.1494. Versus #1176 ≈0.0184 / 0.4609.
- Raw XAUUSD versus held last-step sign agreement Spearman ≈0.0163 inversion ≈0.4852. Versus #1187 ≈0.0393 / 0.4357. Versus #1185 ≈−0.0090 / 0.5191. Versus #1183 ≈0.0026 / 0.5011. Versus #1180 ≈0.3210 / 0.1412. Versus #1176 ≈−0.0106 / 0.5193.
- Rolling level EURUSD versus held last-step ≈−0.0685 / 0.5230. Versus #1187 ≈0.0667 / 0.4702. Versus #1185 ≈0.0612 / 0.4763. Versus #1183 ≈−0.0090 / 0.5036. Versus #1180 ≈0.6111 / 0.2813. Versus #1176 ≈0.0681 / 0.4701.
- Rolling level XAUUSD versus held last-step ≈0.0914 / 0.4634. Versus #1187 ≈−0.0405 / 0.5206. Versus #1185 ≈−0.0423 / 0.5212. Versus #1183 ≈−0.0831 / 0.5285. Versus #1180 ≈0.5632 / 0.2979. Versus #1176 ≈−0.0395 / 0.5227.
- Rolling-level mean abs is recorded and is not the local Spearman gate. EURUSD rolling-level mean abs versus #1180 ≈0.0748. XAUUSD rolling-level mean abs versus #1180 ≈0.0881. Those Spearman and inversion figures stayed inside the rescale gate. Raw live-series mean abs versus held last-step, #1187, #1185, #1183, and #1176 stayed above 0.35 on both books. Raw mean abs versus sealed #1180 was ≈0.1878 on EURUSD and ≈0.2166 on XAUUSD. The local Spearman and inversion gate stayed clear.

Local prescreen hits **4／6**. EURUSD H1 Fail n_is=153 e_is=+0.0674 e_oos=−0.0838；Clear n_is=56 e_is=+0.0201 e_oos=−0.4100；Both n_is=154 e_is=+0.0345 e_oos=−0.0512. XAUUSD H1 Fail n_is=158 e_is=+0.0244 e_oos=+0.2038；Clear n_is=44 e_is=+0.1266 e_oos=−0.4495；Both n_is=159 e_is=−0.0110 e_oos=+0.2112. Full 24 opened because those four cells have n_is≥50 and e_is>0.

Status：`THICK_EDGE_QCSHWLTASAHTF_ZERO_FAMILY_EXHAUSTED` **0／24**. Declared 24. Best nonpass proxy ≈**0.1515%/day** on `XAUUSD-QCSHWLTASAHTF-H4-QcshwltasaFail-L12-M1-R18-TS18`, n_is=137, e_is=−0.0344, e_oos=+0.3755, proxy 0.0015151988011679446, not admitted. Claimable stays 0.2782. ENABLE=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_qcshwltasa_seal_run.log`. Local recheck log `research/evidence/_qcshwltasa_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_quote_close_step_half_window_last_two_absolute_size_agree_proxy_shock_htf_2026_12_12/`.

Runner next family, not opened：`next-class-chosen-at-seal`. No second class. #1187 stays sealed. #1185 stays sealed. #1183 stays sealed. #1180 stays sealed. #1176 stays sealed. #1128 stays held. Pop stays held. Run-length and sign-run stay held. Last-step sign agreement stays held. Open-end size stays unopened.

Local seal commit 24ccdf9e8b5d2651ef4dd7e12416977cce4132c6. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen did not run. Open-end size stays unopened.
