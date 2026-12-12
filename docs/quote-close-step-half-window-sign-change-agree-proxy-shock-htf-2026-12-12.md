# quote-close-step-half-window-sign-change-agree-proxy-shock-htf — Track 2 Q2HR

整理時間：2026-12-12 18:06（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hr-quote-close-step-half-window-sign-change-agree-proxy-shock-htf-a730`  
Local seal finished 2026-12-12 18:06 HKT.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local rerun on DESKTOP-PKSLKH3 is the seal.  
Status：`THICK_EDGE_QCSHWSCAHTF_PASS_BELOW_0P61` 1／24. Local prescreen 3／6 opened the full 24.  
Seal commit：`052f6a87e90c0d07c7d4c2834158c503af3610bc`. The following commit records this SHA. The seal commit is not moved.

## 上游
- #1162 QCSHWCBA：PRESCREEN_FAIL 0／6；full 24 not opened；seal `50bb6de8bc41a17d6a53bf1785d367953b31c88c`
- Best nonpass ≈0.1161%/day not admitted.
- Accepted head `84b41e6d2a8b96ce16965e6d23d16db08125c06a`.
- This tip merge-base equals that accepted head.
- #1162 stays sealed. Do not replace #1162.
- #1160 stays sealed. Accepted #1160 head `e022bcba9398e0a62f3f16651696370efd6a9804`.
- #1158 stays sealed.
- #1156 stays sealed.
- #1152 stays sealed.
- #1104 head `a3c21dc25f791e8cfe578abafa28146e1768374f` is not an ancestor. #1104 stays held unsealed.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- #1128 modal share stays held. Tip `1797b2b1760632bd636d627d14479ff2514034ac` is not an ancestor.
- Pop stays held.

## 機制
- Live series：inside WIN=24, form the 23 close-to-close steps. Split them into the first 11 and the last 12.
- Drop exact-zero steps on each part. Count sign changes among the remaining steps. A part with fewer than two remaining steps contributes count 0.
- The live series is 1 when the two parts have the same sign-change count, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwsca_z_level` calls `quote_close_step_half_window_sign_change_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint：period-4 sine = 1, period-6 sine = 1, period-8 sine = 1, period-12 sine = 1, period-2 alternation = 0, straight line = 1, static parabola = 1, two equal tones = 1, zero-variance = 1.
- Period-2 scores 0 because the first 11 steps change sign 10 times and the last 12 change sign 11 times.
- Mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 1, counts 3 and 3.
- Not the sealed close-step half-window centroid-bin agreement. A straight line and a flat window score 1 here and 0 on #1162.
- Not the sealed close-step half-window dominant-bin agreement. A straight line and a flat window score 1 here and 0 on #1160. The mixed window scores 1 here and 0 on #1160. The mixed-window dominant-bin location is 2/3.
- Not the sealed close half-window agreement. Period-2 scores 0 here and 1 on #1158. A flat window scores 1 here and 0 on #1158.
- Not the sealed dominant harmonic share. Two equal tones score 1 here and 0.5 on #1152. Period-2 scores 0 here and 1 on #1152.
- Not the sealed dominant-bin location. Period-6 scores 1 here and 2/3 on #1156.
- Modes：QcshwscaFail／QcshwscaClear／QcshwscaBoth
- Geometry assert：GEOM_OK. Early = 0.6000, late ≈0.2333, std ≈0.4874. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs. Spearman/inversion hold is |Spearman| ≥0.995 or pair inversion ≤0.01 or ≥0.99. Seed 1166.

## Geometry vs neighbors
Local recheck on the live series. Standing neighbor gate holds a class only when mean abs versus a sealed screen is below 0.20. The geometry path clears that gate.

Early closes follow a period-6 sine, amplitude 0.020. Late closes follow the hash clock, seed 3, scale 0.008. Nearest sealed peer is #1162 centroid-bin agreement, mean abs ≈0.3756, corr ≈0.2963. Versus #1160 mean abs ≈0.4569. Versus #1158 mean abs ≈0.4365. Versus #1152 mean abs ≈0.4156. Versus #1156 mean abs ≈0.4941. Versus change-size reversal share mean abs ≈0.5699. Versus change-size persistence mean abs ≈0.4470. Named neighbors below 0.20：none.

Handed series matches the accepted local level-check series, maxdiff 0 on EURUSD n=8318 and on XAUUSD n=8315. Strategy level matches the rebuilt rolling level, maxdiff 0.

Local Wave32 H1 rolling-level hold did not fire.
- EURUSD H1：n=8272, median ≈0.2622, std ≈0.1086, IQR ≈0.1597, near-median share ≈0.0633. Not nearly constant.
- XAUUSD H1：n=8269, median ≈0.2552, std ≈0.1008, IQR ≈0.1458, near-median share ≈0.0715. Not nearly constant.

Neighbor Spearman/inversion on the strategy level, seed 1166, did not hold. Complements stayed inside the gates.
- EURUSD：#1162 Spearman ≈0.1164 inversion ≈0.4642；#1160 ≈0.1073／0.4567；#1158 ≈0.0025／0.4980；#1152 ≈0.0225／0.4883；#1156 ≈0.0415／0.4858；change-size reversal share ≈−0.0223／0.5037.
- XAUUSD：#1162 Spearman ≈0.1650 inversion ≈0.4462；#1160 ≈0.1220／0.4588；#1158 ≈0.0104／0.4910；#1152 ≈−0.0942／0.5315；#1156 ≈0.0465／0.4789；change-size reversal share ≈−0.0283／0.5113.

## Local screen
Cloud prescreen did not run and is not the seal. Local Wave32 prescreen used EURUSD+XAUUSD H1, n_is≥50 and e_is>0.

Local prescreen hits **3／6**. EURUSD H1 Fail n_is=164 e_is=+0.0666 e_oos=−0.0579；Clear n_is=58 e_is=−0.0548 e_oos=−0.0559；Both n_is=169 e_is=+0.1563 e_oos=−0.2281. XAUUSD H1 Fail n_is=149 e_is=−0.0034 e_oos=+0.2120；Clear n_is=71 e_is=+0.1837 e_oos=−0.5819；Both n_is=152 e_is=−0.1048 e_oos=+0.0608. Full 24 opened because EURUSD Fail, EURUSD Both, and XAUUSD Clear have n_is≥50 and e_is>0.

Status：`THICK_EDGE_QCSHWSCAHTF_PASS_BELOW_0P61` **1／24**. Declared 24. Passer `XAUUSD-QCSHWSCAHTF-H4-QcshwscaBoth-L12-M1-R18-TS18`, n_is=132, e_is=+0.0446, e_oos=+0.0471, proxy 0.00019543165659886223 ≈**0.0195%/day**. Best nonpass proxy ≈**0.0942%/day** on `XAUUSD-QCSHWSCAHTF-H1-QcshwscaFail-L24-M2-R48-TS48`, n_is=149, e_is=−0.0034, e_oos=+0.2120, proxy 0.0009421222542339262, not admitted. Closest nonpass by gate distance is `XAUUSD-QCSHWSCAHTF-H4-QcshwscaFail-L12-M1-R18-TS18`, n_is=125, e_is=+0.0178, e_oos=+0.1351, proxy 0.0005450995848584947, held by e_is knife and IS≪OOS. PASS_BELOW_0P61 does not upgrade claimable. Claimable stays 0.2782. ENABLE=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_qcshwsca_seal_run.log`. Evidence directory `research/evidence/thick_edge_quote_close_step_half_window_sign_change_agree_proxy_shock_htf_2026_12_12/`.

Runner next family, not opened：`next-class-chosen-at-seal`. No second class. #1162 stays sealed. #1128 stays held. Pop stays held.
