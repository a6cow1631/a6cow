# quote-close-step-half-window-last-step-size-agree-proxy-shock-htf — Track 2 Q2HV

整理時間：2026-12-12 19:13（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hv-quote-close-step-half-window-last-step-size-agree-proxy-shock-htf-a730`  
Local seal finished 2026-12-12 19:12 HKT.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local rerun on DESKTOP-PKSLKH3 is the seal.  
Status：`THICK_EDGE_QCSHWLSCAHTF_PASS_BELOW_0P61` 2／24. Local prescreen 4／6 opened the full 24.  
Seal commit：`8388f87c90a9afe62e984ca07de81254e8413c5d`. The following commit records this SHA. The seal commit is not moved.

## 上游
- #1173 QCSHWDSA：local seal `THICK_EDGE_QCSHWDSAHTF_ZERO_FAMILY_EXHAUSTED` 0/24 after local prescreen 2/6；seal `34d81514ba39901065baa05ad32a9028e2442c57`
- Accepted head `f42252e7ba388c7d089d030fd81c513c33bac3f1`.
- This tip merge-base equals that accepted head.
- #1173 stays sealed. Do not replace #1173. Do not reopen displacement-sign agreement.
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

## 機制
- Live series：inside WIN=24, take the 24 closes. The first half is the first 12 closes. The last half is the last 12 closes.
- The first-half last size change compares `abs(close[11] − close[10])` with `abs(close[10] − close[9])`.
- The last-half last size change compares `abs(close[23] − close[22])` with `abs(close[22] − close[21])`.
- A half has no size-change sign when both absolute steps are at most 1e-12, or when the two absolute steps differ by at most 1e-12. The live series is 0 when either half has no size-change sign.
- Otherwise the live series is 1 when both halves grew, or both halves shrank, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwlsca_z_level` calls `quote_close_step_half_window_last_step_size_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 0, period-6 sine = 1, period-8 sine = 0, period-12 sine = 1, period-2 alternation = 0, straight line = 0, static parabola = 0, two equal tones = 1, zero-variance = 0. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 1.
- The scores match the local level-check scores. Not sealed #1173：period-4, period-2, and a straight line score 0 here and 1 on #1173. Not held last-step sign agreement：period-6 scores 1 here and 0 on that held series.
- Modes：QcshwlscaFail／QcshwlscaClear／QcshwlscaBoth
- Geometry assert：GEOM_OK. Early = 0.6625, late ≈0.3333, std ≈0.4996. Early closes follow a period-12 sine, amplitude 0.020. Late closes follow the bins clock, bins 2 through 5. Hash seed 17 and both white clocks on that early path fail the late gate. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs.

## Geometry vs neighbors
- Versus sealed #1162 centroid-bin agreement, mean abs ≈0.3782, Spearman ≈0.2634, inversion ≈0.2434.
- Versus sealed #1152 harmonic share, mean abs ≈0.3820.
- Versus sealed #1158 close half-window agreement, mean abs ≈0.3883.
- Versus sealed #1160 close-step half-window bin agreement, mean abs ≈0.3959.
- Versus sealed #1169 up-count agreement, mean abs ≈0.4188.
- Versus sealed #1173 displacement-sign agreement, mean abs ≈0.4289, Spearman ≈0.1590, inversion ≈0.3382.
- Versus sealed #1171 largest-step side agreement, mean abs ≈0.4416.
- Versus sealed change-size rise share, mean abs ≈0.4730, Spearman ≈0.3843.
- Versus sealed #1156 dominant-bin location, mean abs ≈0.4939.
- Versus sealed #1166 sign-change agreement, mean abs ≈0.5000.
- 94 compared screens. No compared screen has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99.

## Local level
Handed series matches the accepted local level-check series, maxdiff 0 on EURUSD n=8318 and on XAUUSD n=8315. Strategy level matches the rebuilt rolling level, maxdiff 0.

Local Wave32 H1 rolling-level hold did not fire.
- EURUSD H1：n=8272, median ≈0.4826, std ≈0.0250, IQR ≈0.0226, near-median share ≈0.4665. Not nearly constant.
- XAUUSD H1：n=8269, median ≈0.4826, std ≈0.0222, IQR ≈0.0226, near-median share ≈0.4589. Not nearly constant.

Neighbor Spearman/inversion on the strategy level, seed 1173, did not hold. Complements stayed inside the gates.
- EURUSD：held last-step sign agreement Spearman ≈−0.0342 inversion ≈0.5133；#1173 ≈−0.0246／0.5069；#1171 ≈−0.0103／0.4995；#1169 ≈−0.0345／0.5173；#1166 ≈−0.0265／0.5043；#1162 ≈−0.0702／0.5211；#1160 ≈0.0087／0.4926；#1158 ≈−0.0134／0.5042；#1152 ≈0.0335／0.4859；#1156 ≈0.0414／0.4855；late-range ≈−0.0309／0.5116；change-size rise share ≈0.0389／0.4867；shrink share ≈0.0369／0.4859；change-size dispersion ≈−0.0924／0.5395；change-size persistence ≈−0.0150／0.5082；change-size reversal share ≈0.0008／0.5029.
- XAUUSD：held last-step sign agreement Spearman ≈−0.0271 inversion ≈0.5142；#1173 ≈0.0008／0.5000；#1171 ≈−0.0221／0.5102；#1169 ≈−0.0176／0.5027；#1166 ≈0.0024／0.5005；#1162 ≈−0.0587／0.5198；#1160 ≈0.0551／0.4806；#1158 ≈−0.0074／0.5023；#1152 ≈0.0655／0.4791；#1156 ≈0.0148／0.4950；late-range ≈−0.0439／0.5185；change-size rise share ≈−0.0672／0.5211；shrink share ≈0.0219／0.4986；change-size dispersion ≈−0.0293／0.5097；change-size persistence ≈−0.0202／0.5092；change-size reversal share ≈−0.0594／0.5115.

The synthetic preview std ≈0.0104 and IQR 0 is not the desk gate.

## Local screen
Cloud prescreen did not run and is not the seal. Local Wave32 prescreen used EURUSD+XAUUSD H1, n_is≥50 and e_is>0.

Local prescreen hits **4／6**. EURUSD H1 Fail n_is=61 e_is=+0.2014 e_oos=−0.1617；Clear n_is=4 e_is=−0.7647 e_oos=+0.7486；Both n_is=61 e_is=+0.2014 e_oos=−0.1617. XAUUSD H1 Fail n_is=77 e_is=+0.1720 e_oos=+0.0536；Clear n_is=2 e_is=+0.9728 e_oos=−1.0495；Both n_is=77 e_is=+0.1720 e_oos=+0.0536. Full 24 opened because EURUSD Fail, EURUSD Both, XAUUSD Fail, and XAUUSD Both have n_is≥50 and e_is>0.

Status：`THICK_EDGE_QCSHWLSCAHTF_PASS_BELOW_0P61` **2／24**. Declared 24. Passers：`XAUUSD-QCSHWLSCAHTF-H4-QcshwlscaFail-L12-M1-R18-TS18` n_is=112 e_is=+0.2778 e_oos=+0.2743 proxy 0.0008500371568742832 ≈**0.0850%/day**；`XAUUSD-QCSHWLSCAHTF-H4-QcshwlscaBoth-L12-M1-R18-TS18` n_is=113 e_is=+0.2926 e_oos=+0.2743 proxy 0.0008500371568742832 ≈**0.0850%/day**. Neither passer clears 0.611%/day. Best nonpass proxy ≈**0.0138%/day** on `EURUSD-QCSHWLSCAHTF-H1-QcshwlscaClear-L24-M2-R48-TS48`, n_is=4, e_is=−0.7647, e_oos=+0.7486, proxy 0.00013756137787639307, not admitted. Claimable stays 0.2782. ENABLE=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_qcshwlsca_seal_run.log`. Evidence directory `research/evidence/thick_edge_quote_close_step_half_window_last_step_size_agree_proxy_shock_htf_2026_12_12/`.

Runner next family, not opened：`next-class-chosen-at-seal`. No second class. #1173 stays sealed. #1128 stays held. Pop stays held. Run-length and sign-run stay held. Last-step sign agreement stays held.

Do not merge. #1173 stays sealed. #1128 and pop stay held. Run-length and sign-run stay held. Last-step sign agreement stays held. No second class.
