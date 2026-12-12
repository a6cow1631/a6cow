# quote-close-step-half-window-largest-step-side-agree-proxy-shock-htf — Track 2 Q2HT

整理時間：2026-12-12 18:39（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2ht-quote-close-step-half-window-largest-step-side-agree-proxy-shock-htf-a730`  
Local seal finished 2026-12-12 18:39 HKT.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local rerun on DESKTOP-PKSLKH3 is the seal.  
Status：`THICK_EDGE_QCSHWLSSAHTF_ZERO_FAMILY_EXHAUSTED` 0／24. Local prescreen 2／6 opened the full 24.  
Seal commit：`40c17d12d71e957ec41eda8b1705966dd630c306`. The following commit records this SHA. The seal commit is not moved.

## 上游
- #1169 QCSHWUCA：local seal `THICK_EDGE_QCSHWUCAHTF_ZERO_FAMILY_EXHAUSTED` 0/24 after local prescreen 3/6；seal `7ba8b5672534aa902a55e95f144088d26ce3aaea`
- Accepted head `c0bd090e676af593bd69c388787bd19a3ca97a51`.
- This tip merge-base equals that accepted head.
- #1169 stays sealed. Do not replace #1169. Do not reopen up-count agreement.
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
- Half-window displacement-sign agreement stays unopened.
- Pop stays held.

## 機制
- Live series：inside WIN=24, form the 23 close-to-close steps. Split them into the first 11 and the last 12.
- In each half, take the first index of the largest absolute step. A step whose absolute size is within 1e-12 of that half's maximum is the same size, so the first of those indices wins.
- A half whose largest absolute step is 0 has no peak. The live series is 0 when either half has no peak.
- Otherwise a half is late when its peak index is at least floor(half-size/2): first half late at index 5 or later, last half late at index 6 or later.
- The live series is 1 when both halves are late or both are early, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwlssa_z_level` calls `quote_close_step_half_window_largest_step_side_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on the handed series, one WIN=24 window padded past the warm start：period-4 sine = 1 peaks 0/0, period-6 sine = 1 peaks 0/0, period-8 sine = 1 peaks 0/0, period-12 sine = 1 peaks 0/0, period-2 alternation = 1 peaks 0/0, straight line = 1 peaks 0/0, static parabola = 0 peaks 0/11, two equal tones = 1 peaks 0/0, zero-variance = 0 no peak. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 0, peaks 9/0.
- The scores match the local level-check scores.
- Not sealed #1169：the sines, period-2, a straight line, and two equal tones score 1 here and 0 on #1169. A flat window scores 0 here and 1 on #1169.
- Not sealed #1166：period-2 scores 1 here and 0 on #1166. A static parabola and a flat window score 0 here and 1 on #1166. The mixed window scores 0 here and 1 on #1166.
- Modes：QcshwlssaFail／QcshwlssaClear／QcshwlssaBoth
- Geometry assert：GEOM_OK. Early = 1.0000, late ≈0.2917, std ≈0.4862. Early closes follow a period-6 sine, amplitude 0.020. Late closes follow the bins clock, bins 2 through 5. The inherited #1169 hash close clock does not clear this series：early = 1.0000, late ≈0.4167. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs. Spearman/inversion hold is |Spearman| ≥0.995 or pair inversion ≤0.01 or ≥0.99. Seed 1171.

## Geometry vs neighbors
Local recheck on the live series. Standing neighbor gate holds a class only when mean abs versus a sealed screen is below 0.20. The geometry path clears that gate.

Versus sealed #1152 harmonic share, mean abs ≈0.2291, corr ≈0.6948. Versus sealed #1169 up-count agreement, mean abs ≈0.5381, corr ≈0.0672. Versus sealed #1166 sign-change agreement, mean abs ≈0.4036, corr ≈0.2307. Versus #1162 mean abs ≈0.2614, corr ≈0.4463. Versus #1160 mean abs ≈0.2538, corr ≈0.4631. Versus #1158 mean abs ≈0.3147, corr ≈0.3412. Versus #1156 mean abs ≈0.4772, corr ≈−0.3354. Versus change-size rise share mean abs ≈0.5139. Versus shrink share mean abs ≈0.7014. Versus change-size dispersion mean abs ≈0.7914. Versus late-range share mean abs = 0.5000. Named neighbors below 0.20：none. Handoff recorded 92 compared screens and no compared screen with mean abs below 0.20.

Handed series matches the accepted local level-check series, maxdiff 0 on EURUSD n=8318 and on XAUUSD n=8315. Strategy level matches the rebuilt rolling level, maxdiff 0.

Local Wave32 H1 rolling-level hold did not fire.
- EURUSD H1：n=8272, median ≈0.4601, std ≈0.0658, IQR ≈0.0712, near-median share ≈0.1501. Not nearly constant.
- XAUUSD H1：n=8269, median ≈0.4705, std ≈0.0658, IQR ≈0.0573, near-median share ≈0.2080. Not nearly constant.

Neighbor Spearman/inversion on the strategy level, seed 1171, did not hold. Complements stayed inside the gates.
- EURUSD：#1169 Spearman ≈0.0117 inversion ≈0.4846；#1166 ≈0.0302／0.4905；#1162 ≈−0.1094／0.5330；#1160 ≈0.0298／0.4909；#1158 ≈0.0054／0.4940；#1152 ≈0.0333／0.4863；#1156 ≈−0.0603／0.5208；late-range ≈−0.0657／0.5180；change-size rise share ≈0.0381／0.4847；shrink share ≈0.0301／0.4980；change-size dispersion ≈0.1026／0.4648.
- XAUUSD：#1169 Spearman ≈0.0235 inversion ≈0.4946；#1166 ≈−0.0304／0.5143；#1162 ≈0.0181／0.4837；#1160 ≈0.0420／0.4846；#1158 ≈0.0459／0.4857；#1152 ≈0.0129／0.4916；#1156 ≈0.0636／0.4757；late-range ≈0.0630／0.4763；change-size rise share ≈0.0226／0.4923；shrink share ≈−0.0445／0.5113；change-size dispersion ≈−0.0230／0.5088.

## Local screen
Cloud prescreen did not run and is not the seal. Local Wave32 prescreen used EURUSD+XAUUSD H1, n_is≥50 and e_is>0.

Local prescreen hits **2／6**. EURUSD H1 Fail n_is=178 e_is=−0.1549 e_oos=−0.1196；Clear n_is=16 e_is=+0.1525 e_oos=−0.2444；Both n_is=178 e_is=−0.1380 e_oos=−0.1196. XAUUSD H1 Fail n_is=170 e_is=+0.1299 e_oos=−0.0141；Clear n_is=10 e_is=+0.6329 e_oos=+0.2666；Both n_is=170 e_is=+0.1299 e_oos=−0.0141. Full 24 opened because XAUUSD Fail and XAUUSD Both have n_is≥50 and e_is>0.

Status：`THICK_EDGE_QCSHWLSSAHTF_ZERO_FAMILY_EXHAUSTED` **0／24**. Declared 24. Best nonpass proxy ≈**0.0187%/day** on `XAUUSD-QCSHWLSSAHTF-H1-QcshwlssaClear-L24-M2-R48-TS48`, n_is=10, e_is=+0.6329, e_oos=+0.2666, proxy 0.00018705439572471014, not admitted. ZERO_FAMILY_EXHAUSTED does not upgrade claimable. Claimable stays 0.2782. ENABLE=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_qcshwlssa_seal_run.log`. Evidence directory `research/evidence/thick_edge_quote_close_step_half_window_largest_step_side_agree_proxy_shock_htf_2026_12_12/`.

Runner next family, not opened：`next-class-chosen-at-seal`. No second class. #1169 stays sealed. #1128 stays held. Pop stays held. Run-length and sign-run stay held.
