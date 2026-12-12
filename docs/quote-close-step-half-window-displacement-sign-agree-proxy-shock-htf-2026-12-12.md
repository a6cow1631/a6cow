# quote-close-step-half-window-displacement-sign-agree-proxy-shock-htf — Track 2 Q2HU

整理時間：2026-12-12 18:49（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hu-quote-close-step-half-window-displacement-sign-agree-proxy-shock-htf-a730`  
Local seal finished 2026-12-12 18:48 HKT.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local rerun on DESKTOP-PKSLKH3 is the seal.  
Status：`THICK_EDGE_QCSHWDSAHTF_ZERO_FAMILY_EXHAUSTED` 0／24. Local prescreen 2／6 opened the full 24.  
Seal commit：`34d81514ba39901065baa05ad32a9028e2442c57`. The following commit records this SHA. The seal commit is not moved.

## 上游
- #1171 QCSHWLSSA：local seal `THICK_EDGE_QCSHWLSSAHTF_ZERO_FAMILY_EXHAUSTED` 0/24 after local prescreen 2/6；seal `40c17d12d71e957ec41eda8b1705966dd630c306`
- Accepted head `a36bcfd4cbdf98094d1db85e4644fee11a014375`.
- This tip merge-base equals that accepted head.
- #1171 stays sealed. Do not replace #1171. Do not reopen largest-step side agreement.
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
- Half net step-sign agreement is a different series and stays unopened.

## 機制
- Live series：inside WIN=24, take the 24 closes. The first half is the first 12 closes. The last half is the last 12 closes.
- The first-half displacement is `close[11] − close[0]`. The last-half displacement is `close[23] − close[12]`, which skips the middle step.
- A half whose absolute displacement is at most 1e-12 has no sign. The live series is 0 when either half has no sign.
- Otherwise the live series is 1 when the two displacements have the same sign, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwdsa_z_level` calls `quote_close_step_half_window_displacement_sign_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 1, period-6 sine = 1, period-8 sine = 0, period-12 sine = 1, period-2 alternation = 1, straight line = 1, static parabola = 0, two equal tones = 1, zero-variance = 0. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 1.
- The scores match the local level-check scores. Not sealed #1171：period-8 scores 0 here and 1 on #1171. The mixed window scores 1 here and 0 on #1171.
- Not sealed #1169：the listed sines except period-8, period-2, a straight line, and two equal tones score 1 here and 0 on #1169. A flat window scores 0 here and 1 on #1169.
- Modes：QcshwdsaFail／QcshwdsaClear／QcshwdsaBoth
- Geometry assert：GEOM_OK. Early = 0.6625, late ≈0.3333, std ≈0.4998. Early closes follow a period-6 sine, amplitude 0.020. Late closes follow the bins clock, bins 2 through 5. Named hash and white clocks do not clear this series. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs. Spearman/inversion hold is |Spearman| ≥0.995 or pair inversion ≤0.01 or ≥0.99. Seed 1173.

## Geometry vs neighbors
Local recheck on the live series. Standing neighbor gate holds a class only when mean abs versus a sealed screen is below 0.20. The geometry path clears that gate.

Versus sealed #1171 largest-step side agreement, mean abs ≈0.3655, Spearman ≈0.2841, inversion ≈0.2284. Versus sealed #1158 close half-window agreement, mean abs ≈0.3807. Versus sealed #1152 harmonic share, mean abs ≈0.3845. Versus sealed #1160 close-step half-window bin agreement, mean abs ≈0.4112. Versus sealed #1166 sign-change agreement, mean abs ≈0.4239. Versus sealed #1169 up-count agreement, mean abs ≈0.4721. Versus sealed #1162 centroid-bin agreement, mean abs ≈0.4746. Versus sealed #1156 dominant-bin location, mean abs ≈0.5161. 93 compared screens. No compared screen has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99.

Handed series matches the accepted local level-check series, maxdiff 0 on EURUSD n=8318 and on XAUUSD n=8315. Strategy level matches the rebuilt rolling level, maxdiff 0.

Local Wave32 H1 rolling-level hold did not fire.
- EURUSD H1：n=8272, median ≈0.4635, std ≈0.0722, IQR ≈0.0729, near-median share ≈0.1331. Not nearly constant.
- XAUUSD H1：n=8269, median ≈0.4653, std ≈0.0807, IQR ≈0.0764, near-median share ≈0.1435. Not nearly constant.

Neighbor Spearman/inversion on the strategy level, seed 1173, did not hold. Complements stayed inside the gates.
- EURUSD：#1171 Spearman ≈−0.0377 inversion ≈0.5046；#1169 ≈0.0744／0.4766；#1166 ≈0.0360／0.4861；#1162 ≈−0.0049／0.5068；#1160 ≈−0.0381／0.5119；#1158 ≈−0.0238／0.5062；#1152 ≈0.0093／0.4999；#1156 ≈0.1861／0.4363；late-range ≈0.0593／0.4729；change-size rise share ≈−0.0283／0.5098；shrink share ≈0.0128／0.4980；change-size dispersion ≈0.1195／0.4548；change-size persistence ≈0.0284／0.4886；change-size reversal share ≈0.0581／0.4805.
- XAUUSD：#1171 Spearman ≈0.1147 inversion ≈0.4622；#1169 ≈0.0178／0.4953；#1166 ≈0.1078／0.4625；#1162 ≈0.0463／0.4797；#1160 ≈0.0519／0.4837；#1158 ≈−0.0945／0.5356；#1152 ≈−0.0362／0.5101；#1156 ≈0.1137／0.4558；late-range ≈0.0131／0.4933；change-size rise share ≈0.0216／0.4913；shrink share ≈−0.0150／0.5029；change-size dispersion ≈−0.0124／0.5040；change-size persistence ≈0.0480／0.4840；change-size reversal share ≈0.0079／0.4978.

The synthetic preview std ≈0.011 and IQR 0 is not the desk gate.

## Local screen
Cloud prescreen did not run and is not the seal. Local Wave32 prescreen used EURUSD+XAUUSD H1, n_is≥50 and e_is>0.

Local prescreen hits **2／6**. EURUSD H1 Fail n_is=184 e_is=−0.1016 e_oos=−0.1009；Clear n_is=18 e_is=+0.3400 e_oos=+0.2135；Both n_is=184 e_is=−0.1179 e_oos=−0.1975. XAUUSD H1 Fail n_is=173 e_is=+0.0391 e_oos=−0.1565；Clear n_is=11 e_is=+0.4445 e_oos=−0.0091；Both n_is=176 e_is=+0.0717 e_oos=−0.1958. Full 24 opened because XAUUSD Fail and XAUUSD Both have n_is≥50 and e_is>0.

Status：`THICK_EDGE_QCSHWDSAHTF_ZERO_FAMILY_EXHAUSTED` **0／24**. Declared 24. Best nonpass proxy ≈**0.0242%/day** on `GBPUSD-QCSHWDSAHTF-H4-QcshwdsaClear-L12-M1-R18-TS18`, n_is=17, e_is=−0.1142, e_oos=+0.4392, proxy 0.0002420073864703989, not admitted. ZERO_FAMILY_EXHAUSTED does not upgrade claimable. Claimable stays 0.2782. ENABLE=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_qcshwdsa_seal_run.log`. Evidence directory `research/evidence/thick_edge_quote_close_step_half_window_displacement_sign_agree_proxy_shock_htf_2026_12_12/`.

Runner next family, not opened：`next-class-chosen-at-seal`. No second class. #1171 stays sealed. #1128 stays held. Pop stays held. Run-length and sign-run stay held.
