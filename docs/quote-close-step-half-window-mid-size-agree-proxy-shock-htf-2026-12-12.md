# quote-close-step-half-window-mid-size-agree-proxy-shock-htf — Track 2 Q2HY

整理時間：2026-12-12 19:58（香港時間 UTC+8）  
Worker：local desk seal DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hy-quote-close-step-half-window-mid-size-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. The local desk ran the screen and the seal.  
Local prescreen admitted 2/6. Full 24 opened. Pass 2/24, both below 0.611%/day. Do not merge.

## 上游
- #1183 QCSHWTA：local seal `THICK_EDGE_QCSHWTAHTF_PRQCSHWTASEEN_FAIL` 0/6. Full 24 stayed closed. Seal `b93f2cd4f052fbc6fa0c3ab817b254d86f6b9490`
- Accepted head `650cb106acb2b4f90e9c6059588d4ee427a2a156`.
- This tip merge-base equals that accepted head.
- #1183 stays sealed. Do not replace #1183. Do not reopen tercile agreement.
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
- Last-step sign agreement stays held. The local IQR hold is the hold that fired. It is not this tip.
- Quarter displacement, first-size, and early-size stay unopened.
- Pop stays held.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half has 11 absolute close steps. The middle consecutive pair of a half is absolute step index 5 and absolute step index 6. For the first half those steps are `abs(close[6] - close[5])` and `abs(close[7] - close[6])`. For the last half those steps are `abs(close[18] - close[17])` and `abs(close[19] - close[18])`.
- A pair with no size-change sign, including a pair whose two absolute steps are equal within 1e-12, scores that half as 0 and the window as 0. Otherwise the half scores 1 when the later absolute step grew and -1 when it shrank. The live series is 1 when both halves have the same grow or shrink sign, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwmsa_z_level` calls `quote_close_step_half_window_mid_size_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 0, period-6 sine = 0, period-8 sine = 0, period-12 sine = 0, period-2 alternation = 0, straight line = 0, static parabola = 0, two equal tones = 0, zero-variance = 0. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 1.
- Not held last-step sign agreement：period-4, period-12, period-2, a straight line, and two equal tones score 0 here and 1 on that held series. Not sealed #1183：period-4, period-6, period-12, period-2, and two equal tones score 0 here and 1 on #1183. Not sealed #1180：period-4, period-8, period-12, period-2, a straight line, and two equal tones score 0 here and 1 on #1180. Not sealed #1176：period-6 and period-12 score 0 here and 1 on the sealed #1176 module. The mixed window scores 1 on both this series and sealed #1176.
- Modes：QcshwmsaFail／QcshwmsaClear／QcshwmsaBoth
- Geometry assert：GEOM_OK. Early = 0.6625, late ≈0.3333, std ≈0.4997. Early closes follow a period-12 sine, amplitude 0.020. Late closes follow the bins clock, bins 2 through 5. White seed 3 late ≈0.5333 and white seed 17 late = 0.55, both on that early path, fail the late gate. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs. A monotonic rescale is held when |Spearman| ≥ 0.995, or pair inversion ≤ 0.01 or ≥ 0.99.

## Geometry vs neighbors
- Versus sealed #1171 largest-step side agreement, mean abs ≈0.3122, Spearman ≈0.3951, inversion ≈0.1462.
- Versus sealed #1180 absolute last-step size agreement, mean abs ≈0.3782, Spearman ≈0.2431, inversion ≈0.2703.
- Versus sealed #1166 sign-change agreement, mean abs ≈0.3807, Spearman ≈0.2433, inversion ≈0.2687.
- Versus sealed #1152 harmonic share, mean abs ≈0.3825, Spearman ≈0.3206, inversion ≈0.2846.
- Versus sealed #1183 tercile agreement, mean abs ≈0.3832, Spearman ≈0.2921, inversion ≈0.1838.
- Versus sealed #1173 displacement-sign agreement, mean abs ≈0.4213, Spearman ≈0.1734, inversion ≈0.3245.
- Versus sealed #1158 close half-window agreement, mean abs ≈0.4670, Spearman ≈0.0751, inversion ≈0.4235.
- Versus sealed #1176 last-step size-change agreement, mean abs ≈0.5761, Spearman ≈-0.1540, inversion ≈0.6507.
- Versus held last-step sign agreement, mean abs ≈0.2538, Spearman ≈0.5196, inversion ≈0.0728. The inversion hold does not fire.
- 97 compared screens, including sealed #1183. No compared screen has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99. The largest absolute Spearman is ≈0.3951 versus largest-step side agreement. The inversion closest to a hold is ≈0.1462 versus largest-step side agreement. Both stay inside the hold cuts.
- The handed sealed #1183 series matches the sealed #1183 module on the geometry path, maxdiff 0, n=394. The handed sealed #1180 series matches the sealed #1180 module on the same path, maxdiff 0, n=394. The handed sealed #1176 series matches the sealed #1176 module on the same path, maxdiff 0, n=394.

## Screen
Cloud prescreen did not run and is not the seal. The cloud checkout lacked `a6research.wave23_er_push_v1`. That missing module is not a prescreen fail and not a prescreen clear. The local desk ran the screen.

## Local screen
Cloud screen did not run and is not the seal. Local Wave32 prescreen used EURUSD+XAUUSD H1, n_is≥50 and e_is>0.

Identity recheck cleared before the screen. Handed live series matches the handoff definition, maxdiff 0 on EURUSD n=8318 and on XAUUSD n=8315. Strategy level matches the rebuilt rolling level, maxdiff 0. Kept sealed #1183, #1180, and #1176 series match those sealed modules, maxdiff 0. Geometry assert GEOM_OK. Identity reprint matches the handoff: period-4 = 0, period-6 = 0, period-8 = 0, period-12 = 0, period-2 = 0, straight line = 0, static parabola = 0, two equal tones = 0, flat = 0, mixed window = 1. Period-4, period-12, period-2, a straight line, and two equal tones score 0 here and 1 on held last-step sign agreement. Period-4, period-6, period-12, period-2, and two equal tones score 0 here and 1 on sealed #1183. Period-4, period-8, period-12, period-2, a straight line, and two equal tones score 0 here and 1 on sealed #1180. Period-6 and period-12 score 0 here and 1 on the sealed #1176 module. The mixed window scores 1 on both this series and sealed #1176. The rescale hold is the identity stop.

Rolling level, local H1 resample min_children=4. EURUSD n=8272 median ≈0.4826 std ≈0.0250 IQR ≈0.0226 near-median ≈0.4668. XAUUSD n=8269 median ≈0.4826 std ≈0.0222 IQR ≈0.0226 near-median ≈0.4591. Nearly constant did not fire.

Raw live series and rolling level were rechecked against sealed #1183, sealed #1180, sealed #1176, held last-step sign agreement, and the other sealed quote series, including complements. Hold if |Spearman| ≥0.995 or pair inversion ≤0.01 or ≥0.99. RAW_HOLDS []. NEIGHBOR_HOLDS []. The monotonic rescale hold did not fire.
- Raw EURUSD versus held last-step sign agreement Spearman ≈0.0199 inversion ≈0.4903. Versus #1183 ≈−0.0095 / 0.5153. Versus #1180 ≈0.0003 / 0.5051. Versus #1176 ≈−0.0014 / 0.5029.
- Raw XAUUSD versus held last-step sign agreement Spearman ≈−0.0091 inversion ≈0.5153. Versus #1183 ≈−0.0009 / 0.5053. Versus #1180 ≈0.0097 / 0.4745. Versus #1176 ≈0.0025 / 0.5027.
- Rolling level EURUSD versus held last-step ≈−0.0448 / 0.5155. Versus #1183 ≈−0.0484 / 0.5186. Versus #1180 ≈0.0308 / 0.4875. Versus #1176 ≈0.7597 / 0.2035.
- Rolling level XAUUSD versus held last-step ≈−0.0104 / 0.5066. Versus #1183 ≈0.0015 / 0.5029. Versus #1180 ≈−0.0512 / 0.5172. Versus #1176 ≈0.7590 / 0.2053.
- Rolling-level mean abs is recorded and is not the local Spearman gate. EURUSD rolling-level mean abs versus held last-step ≈0.0241 and versus #1176 ≈0.0103. XAUUSD rolling-level mean abs versus held last-step ≈0.0218 and versus #1176 ≈0.0098. Those Spearman and inversion figures stayed inside the rescale gate.

Local prescreen hits **2／6**. EURUSD H1 Fail n_is=62 e_is=+0.2746 e_oos=−0.2973；Clear n_is=4 e_is=−0.4100 e_oos=+0.8400；Both n_is=62 e_is=+0.2746 e_oos=−0.2973. XAUUSD H1 Fail n_is=79 e_is=−0.0358 e_oos=+0.0601；Clear n_is=2 e_is=−0.2022 e_oos=−1.0495；Both n_is=79 e_is=−0.0358 e_oos=+0.0601. Full 24 opened because EURUSD Fail and EURUSD Both have n_is≥50 and e_is>0.

Status：`THICK_EDGE_QCSHWMSAHTF_PASS_BELOW_0P61` **2／24**. Declared 24. Passers：`XAUUSD-QCSHWMSAHTF-H4-QcshwmsaFail-L12-M1-R18-TS18` n_is=107 e_is=+0.0880 e_oos=+0.0692 proxy 0.00023074579361239992 ≈**0.0231%/day**；`XAUUSD-QCSHWMSAHTF-H4-QcshwmsaBoth-L12-M1-R18-TS18` n_is=108 e_is=+0.0936 e_oos=+0.0692 proxy 0.00023074579361239992 ≈**0.0231%/day**. Neither passer clears 0.611%/day. Best nonpass proxy ≈**0.0154%/day** on `EURUSD-QCSHWMSAHTF-H1-QcshwmsaClear-L24-M2-R48-TS48`, n_is=4, e_is=−0.4100, e_oos=+0.8400, proxy 0.0001543513398553755, not admitted. Claimable stays 0.2782. ENABLE=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_qcshwmsa_seal_run.log`. Local recheck log `research/evidence/_qcshwmsa_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_quote_close_step_half_window_mid_size_agree_proxy_shock_htf_2026_12_12/`.

Runner next family, not opened：`next-class-chosen-at-seal`. No second class. #1183 stays sealed. #1180 stays sealed. #1176 stays sealed. #1128 stays held. Pop stays held. Run-length and sign-run stay held. Last-step sign agreement stays held.

Local seal commit `4562bfb28af962291617deccbc9d3a137e03dcff`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen did not run. The next quote class stays unopened.
