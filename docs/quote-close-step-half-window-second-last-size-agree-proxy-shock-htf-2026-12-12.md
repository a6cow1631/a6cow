# quote-close-step-half-window-second-last-size-agree-proxy-shock-htf — Track 2 Q2HZ

整理時間：2026-12-12 20:07（香港時間 UTC+8）  
Worker：local desk seal DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hz-quote-close-step-half-window-second-last-size-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. The local desk ran the screen and the seal.  
Local prescreen admitted 2/6. Full 24 opened. Pass 0/24. Do not merge.

## 上游
- #1185 QCSHWMSA：local seal `THICK_EDGE_QCSHWMSAHTF_PASS_BELOW_0P61` 2/24. Best passer ≈0.0231%/day, below 0.611%/day. Seal `4562bfb28af962291617deccbc9d3a137e03dcff`
- Accepted head `b2c0bd47f69bf06801f0bcd437f432739b91981a`.
- This tip merge-base equals that accepted head.
- #1185 stays sealed. Do not replace #1185. Do not reopen mid-size agreement.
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
- Open-end size and last-two absolute-size stay unopened.
- Pop stays held.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half has 11 absolute close steps. The second-last consecutive pair of a half is absolute step index 8 and absolute step index 9. For the first half those steps are `abs(close[9] - close[8])` and `abs(close[10] - close[9])`. For the last half those steps are `abs(close[21] - close[20])` and `abs(close[22] - close[21])`.
- A pair with no size-change sign, including a pair whose two absolute steps are equal within 1e-12, scores that half as 0 and the window as 0. Otherwise the half scores 1 when the later absolute step grew and -1 when it shrank. The live series is 1 when both halves have the same grow or shrink sign, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwslsa_z_level` calls `quote_close_step_half_window_second_last_size_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 0, period-6 sine = 0, period-8 sine = 1, period-12 sine = 0, period-2 alternation = 0, straight line = 0, static parabola = 0, two equal tones = 1, zero-variance = 0. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 1.
- Not sealed #1185：two equal tones score 1 here and 0 on #1185. Period-8 scores 1 here and 0 on #1185.
- Not sealed #1183：period-4, period-6, period-12, period-2, and two equal tones score differently. Period-8 scores 1 here and 0 on #1183. Two equal tones score 1 on both.
- Not sealed #1180：period-4, period-12, period-2, and a straight line score 0 here and 1 on #1180.
- Not sealed #1176：period-6 and period-12 score 0 here and 1 on the sealed #1176 module. Period-8 scores 1 here and 0 on #1176.
- Modes：QcshwslsaFail／QcshwslsaClear／QcshwslsaBoth
- Geometry assert：GEOM_OK. Early = 0.6625, late ≈0.3333, std ≈0.4996. Early closes follow a period-12 sine, amplitude 0.020. Late closes follow the bins clock, bins 2 through 5. White seed 3 late = 0.525 and white seed 17 late ≈0.5667, both on that early path, fail the late gate. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs. A monotonic rescale is held when |Spearman| ≥ 0.995, or pair inversion ≤ 0.01 or ≥ 0.99.

## Geometry vs neighbors
- Versus sealed #1166 sign-change agreement, mean abs ≈0.2614, Spearman ≈0.4837, inversion ≈0.1046.
- Versus sealed #1185 mid-size agreement, mean abs ≈0.2665, Spearman ≈0.4662, inversion ≈0.1169.
- Versus sealed #1180 absolute last-step size agreement, mean abs ≈0.2944, Spearman ≈0.4108, inversion ≈0.1484.
- Versus sealed #1162 centroid-bin agreement, mean abs ≈0.3376, Spearman ≈0.3475, inversion ≈0.1765.
- Versus sealed #1171 largest-step side agreement, mean abs ≈0.3604, Spearman ≈0.2971, inversion ≈0.2175.
- Versus sealed #1152 harmonic share, mean abs ≈0.3841, Spearman ≈0.3056, inversion ≈0.2946.
- Versus sealed #1176 last-step size-change agreement, mean abs ≈0.4873, Spearman ≈0.0238, inversion ≈0.4762.
- Versus sealed #1183 tercile agreement, mean abs ≈0.5533, Spearman ≈-0.0999, inversion ≈0.6143.
- Versus held last-step sign agreement, mean abs ≈0.4188, Spearman ≈0.1792, inversion ≈0.3194.
- 98 compared screens on the handed module, excluding the live series, including sealed #1185, sealed #1183, sealed #1180, and sealed #1176. No compared screen has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99. The largest absolute Spearman is ≈0.4837 versus sign-change agreement. The inversion closest to a hold is ≈0.1046 versus sign-change agreement. Both stay inside the hold cuts. The monotonic rescale hold does not fire.
- The handed sealed #1185 series matches the sealed #1185 module on the geometry path. The handed sealed #1183, #1180, and #1176 series match those sealed modules on the same path.

## Screen
Cloud prescreen did not run and is not the seal. The cloud checkout lacked `a6research.wave23_er_push_v1`. That missing module is not a prescreen fail and not a prescreen clear. The local desk ran the screen.

## Local screen
Cloud screen did not run and is not the seal. Local Wave32 prescreen used EURUSD+XAUUSD H1, n_is≥50 and e_is>0.

Identity recheck cleared before the screen. Handed live series matches the handoff definition, maxdiff 0 on EURUSD n=8318 and on XAUUSD n=8315. Strategy level matches the rebuilt rolling level, maxdiff 0. Kept sealed #1185, #1183, #1180, and #1176 series match those sealed modules, maxdiff 0. Geometry assert GEOM_OK. Identity reprint matches the handoff: period-4 = 0, period-6 = 0, period-8 = 1, period-12 = 0, period-2 = 0, straight line = 0, static parabola = 0, two equal tones = 1, flat = 0, mixed window = 1. Period-8 and two equal tones score 1 here and 0 on sealed #1185. Period-4, period-6, period-12, period-2, and period-8 score differently from sealed #1183. Period-4, period-12, period-2, and a straight line score 0 here and 1 on sealed #1180. Period-6 and period-12 score 0 here and 1 on the sealed #1176 module, and period-8 scores 1 here and 0 on #1176. Period-4, period-12, period-2, a straight line, and period-8 separate this series from held last-step sign agreement. The mixed window scores 1 on this series and on sealed #1185, #1183, #1180, and #1176, so that window does not separate them. The named separating windows still separate the series. The rescale hold is the identity stop.

Rolling level, local H1 resample min_children=4. EURUSD n=8272 median ≈0.4826 std ≈0.0250 IQR ≈0.0226 near-median ≈0.4666. XAUUSD n=8269 median ≈0.4826 std ≈0.0222 IQR ≈0.0226 near-median ≈0.4589. Nearly constant did not fire.

Raw live series and rolling level were rechecked against sealed #1185, sealed #1183, sealed #1180, sealed #1176, held last-step sign agreement, and the other sealed quote series, including complements. Hold if |Spearman| ≥0.995 or pair inversion ≤0.01 or ≥0.99. RAW_HOLDS []. NEIGHBOR_HOLDS []. The monotonic rescale hold did not fire.
- Raw EURUSD versus held last-step sign agreement Spearman ≈0.0028 inversion ≈0.4987. Versus #1185 ≈0.0140 / 0.5011. Versus #1183 ≈0.0001 / 0.4939. Versus #1180 ≈−0.0059 / 0.5244. Versus #1176 ≈0.1013 / 0.4024.
- Raw XAUUSD versus held last-step sign agreement Spearman ≈−0.0026 inversion ≈0.4977. Versus #1185 ≈0.0063 / 0.4997. Versus #1183 ≈0.0087 / 0.4861. Versus #1180 ≈0.0202 / 0.4528. Versus #1176 ≈0.0893 / 0.4052.
- Rolling level EURUSD versus held last-step ≈−0.0366 / 0.5114. Versus #1185 ≈0.8150 / 0.1694. Versus #1183 ≈−0.0361 / 0.5132. Versus #1180 ≈0.0328 / 0.4841. Versus #1176 ≈0.9388 / 0.0919.
- Rolling level XAUUSD versus held last-step ≈−0.0233 / 0.5038. Versus #1185 ≈0.8139 / 0.1736. Versus #1183 ≈−0.0115 / 0.5014. Versus #1180 ≈−0.0455 / 0.5203. Versus #1176 ≈0.9406 / 0.0872.
- Rolling-level mean abs is recorded and is not the local Spearman gate. EURUSD rolling-level mean abs versus #1185 ≈0.0089 and versus #1176 ≈0.0052. XAUUSD rolling-level mean abs versus #1185 ≈0.0086 and versus #1176 ≈0.0051. Those Spearman and inversion figures stayed inside the rescale gate. Raw live-series mean abs versus held last-step, #1185, #1183, #1180, and #1176 stayed above 0.44 on both books.

Local prescreen hits **2／6**. EURUSD H1 Fail n_is=61 e_is=+0.2767 e_oos=−0.1940；Clear n_is=4 e_is=−0.4100 e_oos=+1.5933；Both n_is=61 e_is=+0.2767 e_oos=−0.1940. XAUUSD H1 Fail n_is=76 e_is=−0.0032 e_oos=+0.1026；Clear n_is=2 e_is=+0.9290 e_oos=−1.0495；Both n_is=76 e_is=−0.0032 e_oos=+0.1026. Full 24 opened because EURUSD Fail and EURUSD Both have n_is≥50 and e_is>0.

Status：`THICK_EDGE_QCSHWSLSAHTF_ZERO_FAMILY_EXHAUSTED` **0／24**. Declared 24. Best nonpass proxy ≈**0.0293%/day** on `EURUSD-QCSHWSLSAHTF-H1-QcshwslsaClear-L24-M2-R48-TS48`, n_is=4, e_is=−0.4100, e_oos=+1.5933, proxy 0.00029277754147171597, not admitted. Claimable stays 0.2782. ENABLE=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_qcshwslsa_seal_run.log`. Local recheck log `research/evidence/_qcshwslsa_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_quote_close_step_half_window_second_last_size_agree_proxy_shock_htf_2026_12_12/`.

Runner next family, not opened：`next-class-chosen-at-seal`. No second class. #1185 stays sealed. #1183 stays sealed. #1180 stays sealed. #1176 stays sealed. #1128 stays held. Pop stays held. Run-length and sign-run stay held. Last-step sign agreement stays held. Open-end size and last-two absolute size stay unopened.

Local seal commit 955f5dcd53f30d55a32cbd0554a1941eed12266c. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen did not run. The next quote class stays unopened.
