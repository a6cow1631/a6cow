# quote-close-step-half-window-up-count-agree-proxy-shock-htf — Track 2 Q2HS

整理時間：2026-12-12 18:28（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hs-quote-close-step-half-window-up-count-agree-proxy-shock-htf-a730`  
Local seal finished 2026-12-12 18:27 HKT.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local rerun on DESKTOP-PKSLKH3 is the seal.  
Status：`THICK_EDGE_QCSHWUCAHTF_ZERO_FAMILY_EXHAUSTED` 0／24. Local prescreen 3／6 opened the full 24.  
Seal commit：`7ba8b5672534aa902a55e95f144088d26ce3aaea`. The following commit records this SHA. The seal commit is not moved.

## 上游
- #1166 QCSHWSCA：local seal `THICK_EDGE_QCSHWSCAHTF_PASS_BELOW_0P61` 1/24；seal `052f6a87e90c0d07c7d4c2834158c503af3610bc`
- Accepted head `ace728e0bb5e87ee1bab2124db48fd8d4c3ff0cb`.
- This tip merge-base equals that accepted head.
- #1166 stays sealed. Do not replace #1166. Do not reopen sign-change agreement.
- #1162 stays sealed. Accepted #1162 head `84b41e6d2a8b96ce16965e6d23d16db08125c06a`.
- #1160 stays sealed.
- #1158 stays sealed.
- #1156 stays sealed.
- #1152 stays sealed.
- #1104 head `a3c21dc25f791e8cfe578abafa28146e1768374f` is not an ancestor. #1104 stays held unsealed.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- #1128 modal share stays held. Tip `1797b2b1760632bd636d627d14479ff2514034ac` is not an ancestor.
- Run-length agreement and sign-run stay held. They are not this tip.
- Pop stays held.

## 機制
- Live series：inside WIN=24, form the 23 close-to-close steps. Split them into the first 11 and the last 12.
- Drop exact-zero steps on each part. Count the remaining steps that are strictly positive.
- A part with no remaining step contributes count 0.
- The live series is 1 when the two counts are equal, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwuca_z_level` calls `quote_close_step_half_window_up_count_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on the handed series, one WIN=24 window padded past the warm start：period-4 sine = 0 counts 5/6, period-6 sine = 0 counts 5/6, period-8 sine = 0 counts 6/5, period-12 sine = 0 counts 5/6, period-2 alternation = 0 counts 5/6, straight line = 0 counts 11/12, static parabola = 0 counts 0/11, two equal tones = 0 counts 5/6, zero-variance = 1 counts 0/0. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 0, counts 5/6.
- The scores match the local level-check scores. The handed period-6 count is 5 and 6. The handed tip text had listed 3 and 4; the local reprint uses the handed series.
- Not sealed #1166：the listed sines, a straight line, a static parabola, two equal tones, and the mixed window score 0 here and 1 on #1166. A flat window scores 1 on both. Period-2 scores 0 on both.
- Not sealed centroid-bin agreement：the sines score 0 here and 1 on #1162, and a flat window scores 1 here and 0 on #1162.
- Modes：QcshwucaFail／QcshwucaClear／QcshwucaBoth
- Geometry assert：GEOM_OK. Early = 0.6625, late ≈0.2917, std ≈0.4906. Early closes follow a period-6 sine, amplitude 0.010. Late closes follow the hash clock, seed 17, scale 0.008. The inherited #1166 close clock does not clear this series：early ≈0.1375, late ≈0.4167. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs. Spearman/inversion hold is |Spearman| ≥0.995 or pair inversion ≤0.01 or ≥0.99. Seed 1169.

## Geometry vs neighbors
Local recheck on the live series. Standing neighbor gate holds a class only when mean abs versus a sealed screen is below 0.20. The geometry path clears that gate.

Versus sealed #1166 sign-change agreement, mean abs ≈0.3934, corr ≈0.1853. Versus sealed #1162 centroid-bin agreement, mean abs ≈0.4315, corr ≈0.1960. Versus #1160 mean abs ≈0.3604, corr ≈0.3182. Versus #1158 mean abs ≈0.4569. Versus #1152 mean abs ≈0.4402. Versus #1156 mean abs ≈0.4069. Versus change-size rise share mean abs ≈0.5095. Versus shrink share mean abs ≈0.5095. Versus change-size dispersion mean abs ≈0.5396. Named neighbors below 0.20：none. Handoff recorded 91 compared screens and no compared screen with mean abs below 0.20.

Handed series matches the accepted local level-check series, maxdiff 0 on EURUSD n=8318 and on XAUUSD n=8315. Strategy level matches the rebuilt rolling level, maxdiff 0.

Local Wave32 H1 rolling-level hold did not fire.
- EURUSD H1：n=8272, median ≈0.2569, std ≈0.0946, IQR ≈0.1319, near-median share ≈0.0710. Not nearly constant.
- XAUUSD H1：n=8269, median ≈0.2622, std ≈0.1010, IQR ≈0.1493, near-median share ≈0.0666. Not nearly constant.

Neighbor Spearman/inversion on the strategy level, seed 1169, did not hold. Complements stayed inside the gates.
- EURUSD：#1166 Spearman ≈0.0255 inversion ≈0.4891；#1162 ≈−0.0462／0.5197；#1160 ≈0.0544／0.4822；#1158 ≈0.1475／0.4539；#1152 ≈−0.0924／0.5251；#1156 ≈0.0805／0.4730；change-size rise share ≈0.0371／0.4880；shrink share ≈−0.0025／0.4959；change-size dispersion ≈0.0533／0.4815.
- XAUUSD：#1166 Spearman ≈0.0843 inversion ≈0.4655；#1162 ≈−0.0190／0.5088；#1160 ≈0.0062／0.5027；#1158 ≈0.0263／0.4891；#1152 ≈−0.0945／0.5317；#1156 ≈0.2312／0.4237；change-size rise share ≈0.0335／0.4907；shrink share ≈−0.0511／0.5125；change-size dispersion ≈−0.0205／0.5028.

## Local screen
Cloud prescreen did not run and is not the seal. Local Wave32 prescreen used EURUSD+XAUUSD H1, n_is≥50 and e_is>0.

Local prescreen hits **3／6**. EURUSD H1 Fail n_is=131 e_is=+0.0424 e_oos=−0.3148；Clear n_is=63 e_is=−0.0611 e_oos=−0.4795；Both n_is=133 e_is=+0.0694 e_oos=−0.3148. XAUUSD H1 Fail n_is=141 e_is=−0.0807 e_oos=−0.0935；Clear n_is=65 e_is=+0.2988 e_oos=+0.0077；Both n_is=143 e_is=−0.0208 e_oos=+0.0543. Full 24 opened because EURUSD Fail, EURUSD Both, and XAUUSD Clear have n_is≥50 and e_is>0.

Status：`THICK_EDGE_QCSHWUCAHTF_ZERO_FAMILY_EXHAUSTED` **0／24**. Declared 24. Best nonpass proxy ≈**0.0602%/day** on `XAGUSD-QCSHWUCAHTF-H1-QcshwucaBoth-L24-M2-R48-TS48`, n_is=149, e_is=−0.0976, e_oos=+0.1274, proxy 0.0006024568358076987, not admitted. ZERO_FAMILY_EXHAUSTED does not upgrade claimable. Claimable stays 0.2782. ENABLE=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_qcshwuca_seal_run.log`. Evidence directory `research/evidence/thick_edge_quote_close_step_half_window_up_count_agree_proxy_shock_htf_2026_12_12/`.

Runner next family, not opened：`next-class-chosen-at-seal`. No second class. #1166 stays sealed. #1128 stays held. Pop stays held. Run-length and sign-run stay held.
