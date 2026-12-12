# quote-close-step-half-window-tercile-agree-proxy-shock-htf — Track 2 Q2HX

整理時間：2026-12-12 19:47（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hx-quote-close-step-half-window-tercile-agree-proxy-shock-htf-a730`  
Local seal：PRESCREEN_FAIL 0／6. Full 24 stayed closed.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.  
Do not merge.

## 上游
- #1180 QCSHWALSA：local seal `THICK_EDGE_QCSHWALSAHTF_PASS_BELOW_0P61` 1/24 after local prescreen 3/6；seal `a5b064ceade15db06f714b565dbdedfc2280b3c1`
- Accepted head `35b91732432a63dc902a0d2f5180c4f3cfc67544`.
- This tip merge-base equals that accepted head.
- #1180 stays sealed. Do not replace #1180. Do not reopen absolute last-step size agreement.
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
- Pop stays held.

## 機制
- Live series：inside WIN=24, take the 24 closes. The window tercile uses the minimum and maximum close of those 24 closes.
- A flat window, whose close range is at most 1e-12, scores 0. Otherwise `close[11]` and `close[23]` are each placed in the lower, middle, or upper tercile of that window range. A location below one third is the lower tercile. A location below two thirds is the middle tercile. The live series is 1 when both half-end closes fall in the same tercile, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwta_z_level` calls `quote_close_step_half_window_tercile_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 1, period-6 sine = 1, period-8 sine = 0, period-12 sine = 1, period-2 alternation = 1, straight line = 0, static parabola = 0, two equal tones = 1, zero-variance = 0. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 1.
- Not held last-step sign agreement：period-6 scores 1 here and 0 on that held series, and a straight line scores 0 here and 1 on that held series. Not sealed #1180：period-6 scores 1 here and 0 on #1180, period-8 scores 0 here and 1 on #1180, and a straight line scores 0 here and 1 on #1180. Not sealed #1176：period-4, period-12, period-2, and the mixed window score 1 here and 0 on #1176.
- Modes：QcshwtaFail／QcshwtaClear／QcshwtaBoth
- Geometry assert：GEOM_OK. Early = 1.0, late ≈0.2917, std ≈0.4868. Early closes follow a period-6 sine, amplitude 0.020. Late closes follow the hash clock, seed 17, scale 0.008. Hash seed 3, both white clocks, and the bins clock on that early path fail the late gate. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs. A monotonic rescale is held when |Spearman| ≥ 0.995, or pair inversion ≤ 0.01 or ≥ 0.99.

## Geometry vs neighbors
- Versus sealed #1158 close half-window agreement, mean abs ≈0.2157, Spearman ≈0.5465, inversion ≈0.0759.
- Versus sealed #1160 close-step half-window bin agreement, mean abs ≈0.2208, Spearman ≈0.5442, inversion ≈0.0765.
- Versus sealed #1162 centroid-bin agreement, mean abs ≈0.2284, Spearman ≈0.5157, inversion ≈0.0882.
- Versus sealed #1152 harmonic share, mean abs ≈0.2386, Spearman ≈0.6214, inversion ≈0.1466.
- Versus sealed #1171 largest-step side agreement, mean abs ≈0.2690, Spearman ≈0.4197, inversion ≈0.1325.
- Versus sealed #1180 absolute last-step size agreement, mean abs ≈0.4112, Spearman ≈0.2365, inversion ≈0.2594.
- Versus sealed #1173 displacement-sign agreement, mean abs ≈0.4289, Spearman ≈0.0960, inversion ≈0.4008.
- Versus sealed #1176 last-step size-change agreement, mean abs ≈0.4416, Spearman ≈0.0909, inversion ≈0.4072.
- Versus held last-step sign agreement, mean abs ≈0.4315, Spearman ≈0.0626, inversion ≈0.4324. The inversion hold does not fire.
- 96 compared screens, including sealed #1180. No compared screen has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99. The largest absolute Spearman is ≈0.7363 versus close-step shrink share. The inversion closest to a hold is ≈0.9526 versus close-in-prior-body. Both stay inside the hold cuts.
- The handed sealed #1180 series matches the sealed #1180 module on the geometry path, maxdiff 0, n=394. The handed sealed #1176 series matches the sealed #1176 module on the same path, maxdiff 0, n=394.

## Screen
Cloud prescreen did not run and is not the seal. The cloud checkout lacked `a6research.wave23_er_push_v1`. That missing module is not a prescreen fail and not a prescreen clear. The local desk ran the screen.

## Local screen
Cloud screen did not run and is not the seal. Local Wave32 prescreen used EURUSD+XAUUSD H1, n_is≥50 and e_is>0.

Identity recheck cleared before the screen. Handed live series matches the handoff definition, maxdiff 0 on EURUSD n=8318 and on XAUUSD n=8315. Strategy level matches the rebuilt rolling level, maxdiff 0. Geometry assert GEOM_OK. Identity reprint matches the handoff: period-4 = 1, period-6 = 1, period-8 = 0, period-12 = 1, period-2 = 1, straight line = 0, static parabola = 0, two equal tones = 1, flat = 0, mixed window = 1. Period-6 scores 1 here and 0 on held last-step sign agreement. A straight line scores 0 here and 1 on that held series. Period-6 scores 1 here and 0 on sealed #1180. Period-8 scores 0 here and 1 on #1180. A straight line scores 0 here and 1 on #1180. Period-4 and period-2 score 1 here and 0 on sealed #1176. The handoff also said period-12 and the mixed window score 0 on #1176. The sealed #1176 module scores 1 on those two windows, and the kept #1176 series matches that module. Period-4 and period-2 still separate this series from sealed #1176. The rescale hold is the identity stop.

Rolling level, local H1 resample min_children=4. EURUSD n=8272 median ≈0.3854 std ≈0.1005 IQR ≈0.1354 near-median ≈0.0800. XAUUSD n=8269 median ≈0.3681 std ≈0.1005 IQR ≈0.1389 near-median ≈0.0792. Nearly constant did not fire.

Raw live series and rolling level were rechecked against sealed #1180, sealed #1176, held last-step sign agreement, and the other sealed quote series, including complements. Hold if |Spearman| ≥0.995 or pair inversion ≤0.01 or ≥0.99. RAW_HOLDS []. NEIGHBOR_HOLDS []. The monotonic rescale hold did not fire.
- Raw EURUSD versus held last-step sign agreement Spearman ≈0.0125 inversion ≈0.4964. Versus #1180 ≈−0.0080 / 0.5124. Versus #1176 ≈0.0142 / 0.4863.
- Raw XAUUSD versus held last-step sign agreement Spearman ≈0.0212 inversion ≈0.4796. Versus #1180 ≈0.0059 / 0.4874. Versus #1176 ≈−0.0140 / 0.5185.
- Rolling level EURUSD versus held last-step ≈−0.0573 / 0.5198. Versus #1180 ≈0.0413 / 0.4788. Versus #1176 ≈−0.0316 / 0.5099.
- Rolling level XAUUSD versus held last-step ≈0.0337 / 0.4956. Versus #1180 ≈−0.0762 / 0.5266. Versus #1176 ≈−0.0165 / 0.5100.
- Rolling-level mean abs is recorded and is not the local Spearman gate. XAUUSD rolling-level mean abs versus #1173 ≈0.1151, versus #1169 ≈0.1318, versus #1166 ≈0.1444. Those Spearman and inversion figures stayed inside the rescale gate.

Local prescreen hits **0／6**. EURUSD H1 Fail n_is=178 e_is=−0.0895 e_oos=−0.1642；Clear n_is=40 e_is=−0.3345 e_oos=−0.1801；Both n_is=182 e_is=−0.1039 e_oos=−0.1985. XAUUSD H1 Fail n_is=181 e_is=−0.1661 e_oos=−0.0155；Clear n_is=47 e_is=−0.0802 e_oos=+0.0959；Both n_is=184 e_is=−0.1505 e_oos=−0.0367. Full 24 stayed closed because no cell has n_is≥50 and e_is>0.

Status：`THICK_EDGE_QCSHWTAHTF_PRQCSHWTASEEN_FAIL` **0／6**. Declared 24. Full 24 stayed closed. Best nonpass proxy ≈**0.0135%/day** on `XAUUSD-QCSHWTAHTF-H1-QcshwtaClear-L24-M2-R48-TS48`, n_is=47, e_is=−0.0802, e_oos=+0.0959, proxy 0.00013460488549336442, not admitted. Claimable stays 0.2782. ENABLE=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_qcshwta_seal_run.log`. Local recheck log `research/evidence/_qcshwta_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_quote_close_step_half_window_tercile_agree_proxy_shock_htf_2026_12_12/`.

Runner next family, not opened：`next-class-chosen-at-seal`. No second class. #1180 stays sealed. #1176 stays sealed. #1128 stays held. Pop stays held. Run-length and sign-run stay held. Last-step sign agreement stays held.

Local seal commit `b93f2cd4f052fbc6fa0c3ab817b254d86f6b9490`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen did not run. The next quote class stays unopened.
