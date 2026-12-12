# quote-close-step-half-window-half-size-turn-count-agree-proxy-shock-htf — Track 2 Q2IL

整理時間：2026-12-12 22:33（香港時間 UTC+8）  
Branch：`cursor/q2il-quote-close-step-half-window-half-size-turn-count-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local desk seal ZERO_FAMILY_EXHAUSTED 0/24.  
Do not merge.

## 上游
- #1210 QCSHWSSMA：local seal `THICK_EDGE_QCSHWSSMAHTF_ZERO_FAMILY_EXHAUSTED` 0/24. Local prescreen 2/6. Best nonpass ≈0.1236%/day, not admitted. Seal `2c9cab67b892276e4d88b29eec81149572494df1`
- Accepted head `cd6552a5ca1586305ff8bad1f608b8be7989f3bd`.
- This tip merge-base equals that accepted head.
- #1210 stays accepted. Do not replace #1210. Do not reopen second-step magnitude agreement.
- #1207 stays sealed. Do not reopen third-last size-change magnitude agreement.
- #1205 stays sealed. #1203 stays sealed. #1201 stays sealed. #1199 stays sealed. #1197 stays sealed. #1195 stays sealed. #1193 stays sealed. #1191 stays sealed. #1189 stays sealed. #1187 stays sealed. #1185 stays sealed. #1183 stays sealed. #1180 stays sealed. #1176 stays sealed.
- #1128 modal share stays held. Tip `1797b2b1760632bd636d627d14479ff2514034ac` is not an ancestor.
- #1104 head `a3c21dc25f791e8cfe578abafa28146e1768374f` is not an ancestor.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- Half size-rise count agreement stays held. Size-fall count, equal-size count, and rise-count agreement within one count stay closed.
- Half-share swaps and half-dispersion swaps stay closed.
- Sixth-last size-change magnitude, larger open-end step magnitude, half path-length magnitude, half median-step magnitude, seventh-last through tenth-last, fifth-last, last-step sign, run-length, sign-run, and half-window absolute-step size persistence stay closed.
- Pop stays held. Floor-isolation and order stay held.
- #1211 is a separate desk seal and is not this tip.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half has 11 absolute close steps and 10 consecutive size changes. Drop size changes of at most 1e-12. A size turn is a sign change among the remaining size-change signs. A half with fewer than two nonzero size changes has turn count 0. The live series is 1 when the two halves have the same size-turn count, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- `compute_qcshwstca_z_level` calls `quote_close_step_half_window_half_size_turn_count_agree_series`. The strategy calls that level. LOOK_H1=24.
- Identity reprint on one WIN=24 window, padded past the warm start：period-4 sine = 1, period-6 sine = 1, period-8 sine = 1, period-12 sine = 1, period-2 alternation = 1, straight line = 1, static parabola = 1, two equal tones = 1, zero-variance = 1. The mixed window `1.30 + 0.020 sin(2πi/6) + 0.012 sin(2πi/4 + 0.7)` scores 1. Turn counts：period-4 0 and 0, period-6 6 and 6, period-8 4 and 4, period-12 3 and 3, period-2 0 and 0, line 0 and 0, parabola 0 and 0, flat 0 and 0, two equal tones 4 and 4, mixed 8 and 8.
- No listed sealed peer reprinted that vector. Nearest listed identity distance is 0.1, against sealed #1166, sealed close half-window bin agreement, and sealed close-path tortuosity. The identity match is not a hold.
- Synthetic maxdiff versus sealed #1210 is 1, 160 of 474 bars. Versus sealed #1166, maxdiff is 1, 151 of 474. Versus held half size-rise count agreement, maxdiff is 1, 160 of 474. Live H1 maxdiff is unmeasured. The wave32 caches are absent. Public bars were not downloaded. Unmeasured live maxdiff is neither a pass nor a hold.
- Not sealed #1210：period-6 and the static parabola score 1 here and 0 on #1210. Identity distance 0.3.
- Not held half size-rise count agreement：the static parabola scores 1 here and 0 there. Identity distance 0.1.
- Modes：QcshwstcaFail／QcshwstcaClear／QcshwstcaBoth
- Geometry assert：GEOM_OK when the handed module matches the scan. Early = 1.0, late ≈0.2667, std ≈0.4874. Early closes follow a period-6 sine, amplitude 0.020. Late closes follow the white clock, seed 17 and scale 0.012. The white clock consumes the generator only on late bars. Geometry is not a daily rate and is not the seal.
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs. A monotonic rescale is held when |Spearman| ≥ 0.995, or pair inversion ≤ 0.01 or ≥ 0.99.

## Geometry vs neighbors
- Versus sealed close half-window bin agreement, mean abs ≈0.2081, Spearman ≈0.5737, inversion ≈0.0647.
- Versus sealed #1189 last-two absolute-size agreement, mean abs ≈0.2081, Spearman ≈0.5721, inversion ≈0.0656.
- Versus sealed #1183 tercile agreement, mean abs ≈0.2538, Spearman ≈0.4554, inversion ≈0.1138.
- Versus sealed #1171 largest-step side agreement, mean abs ≈0.2741, Spearman ≈0.4040, inversion ≈0.1324.
- Versus sealed absolute-step change-size reversal share, mean abs ≈0.2926, Spearman ≈0.7128, inversion ≈0.0869.
- Versus sealed #1195 open-end magnitude agreement, mean abs ≈0.3274.
- Versus sealed #1180 absolute last-step size agreement, mean abs ≈0.3528.
- Versus sealed #1210 second-step magnitude agreement, mean abs ≈0.3807, Spearman ≈0.2858, inversion ≈0.2197.
- Versus sealed close-path tortuosity, mean abs ≈0.3801.
- Versus sealed #1166 sign-change agreement, mean abs ≈0.3909.
- Versus sealed absolute-step change-size rise share, mean abs ≈0.5286.
- Versus held last-step sign agreement, mean abs ≈0.4391. Complement mean abs ≈0.5609.
- Versus held half size-rise count agreement, the handoff mean abs was ≈0.2030. The local desk remeasure on the handed path is mean abs 0.500000, Spearman ≈0.097302, inversion ≈0.374626. That held class stays held. The local margin stays at or above 0.20.
- Versus held half-window absolute-step size persistence, mean abs ≈0.6371.
- 110 compared screens. No compared screen has mean abs below 0.20. No complement of a compared screen has mean abs below 0.20. No compared screen has |Spearman| ≥ 0.995 or inversion ≤ 0.01 or ≥ 0.99. The largest absolute Spearman is ≈0.7128 versus sealed absolute-step change-size reversal share. The handoff inversion closest to a hold is ≈0.0561 versus sealed cross-symbol range dominance. The local desk remeasure leaves cross-symbol range dominance unscored on the geometry path, n=0. Local closest inversion is ≈0.062150 versus sealed close half-window bin agreement, and the printed closest figure is ≈0.937850 versus the complement of that peer. Both stay inside the hold cuts.
- The handed sealed #1210, #1207, #1166, close half-window bin agreement, close-path tortuosity, and #1189 series match those sealed modules on a 500-bar synthetic path, maxdiff 0, n=474. The handed live series matches the handoff definition on the geometry path, maxdiff 0, n=394.
- Forty named paths cleared geometry. Two survived the neighbor holds. The handed path is the wider survivor, white period-6 amp 0.020 seed 17, scale 0.012. Nearest mean abs ≈0.20812182741116753 versus sealed close half-window bin agreement. The other survivor is white period-6 amp 0.010 seed 17, nearest mean abs ≈0.2056 versus the same peer.

## Screen
Cloud screen did not run and is not the seal. The local desk screen is the screen of record.

Geometry reprint early = 1.0, late ≈0.266667, std ≈0.487369, n=394. GEOM_OK. Late stayed below 0.35. Handed live series matches the handoff definition, maxdiff 0. Versus sealed close half-window bin agreement, local mean abs ≈0.208122, Spearman ≈0.573662, inversion ≈0.062150. Local nearest mean abs stayed at or above 0.20. Versus sealed #1189 mean abs ≈0.208122. Versus sealed #1210 mean abs ≈0.380711. Versus sealed #1166 mean abs ≈0.390863. Versus held half size-rise count agreement local mean abs 0.500000. GEOM_HOLDS []. H1 EURUSD n=8344 and XAUUSD n=8341. Rolling level is not nearly constant. RAW_HOLDS []. NEIGHBOR_HOLDS []. Local H1 resample `min_children=4`. H4 `min_children=8`. LOOK_H4=12 formed 2112 finite EURUSD levels and 2207 finite XAUUSD levels. Local inversion seed 1212. Live H1 series does not reprint sealed #1210 or held half size-rise count agreement. EURUSD live maxdiff versus sealed #1210 is 1, finite 8318, disagree 2515. XAUUSD live maxdiff versus sealed #1210 is 1, finite 8315, disagree 2541. Identity vector is all ones. That vector does not reprint a named sealed peer. Period-6 and the static parabola still separate this class from sealed #1210.

Local prescreen hits **2／6**. EURUSD H1 Fail n_is=158 e_is=+0.2740 e_oos=−0.2183；Clear n_is=45 e_is=−0.4824 e_oos=−0.6275；Both n_is=159 e_is=+0.2084 e_oos=−0.3353. XAUUSD H1 Fail n_is=173 e_is=−0.0189 e_oos=−0.0790；Clear n_is=57 e_is=−0.2035 e_oos=+0.3676；Both n_is=178 e_is=−0.0213 e_oos=+0.0199. EURUSD Fail and EURUSD Both have n_is≥50 and e_is>0, so the full 24 opened. Both admitted cells failed the hard screen on OOS decay. Full 24 pass 0/24.

Status：`THICK_EDGE_QCSHWSTCAHTF_ZERO_FAMILY_EXHAUSTED` **0／24**. Best nonpass proxy ≈**0.0726%/day** on `XAUUSD-QCSHWSTCAHTF-H4-QcshwstcaFail-L12-M1-R18-TS18`, n_is=123, e_is=−0.066337, e_oos=+0.197122, proxy 0.0007262401143279916, not admitted. Closest nonpass by the runner closeness score is `EURUSD-QCSHWSTCAHTF-H4-QcshwstcaBoth-L12-M1-R18-TS18`, n_is=125, e_is=+0.043992, e_oos=+0.102047, proxy 0.0004187419714347512, failed IS≪OOS. No cell cleared the hard screen. Any admit below 0.611%/day is rejected. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_qcshwstca_seal_run.log`. Local recheck log `research/evidence/_qcshwstca_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_quote_close_step_half_window_half_size_turn_count_agree_proxy_shock_htf_2026_12_12/`. Public bars were not downloaded.

Runner next family, not opened：`next-class-chosen-at-seal`. This tip does not name the next class. No second class. #1210 stays accepted. #1211 stays a separate desk seal. #1128 stays held. Pop stays held. Floor-isolation and order stay held. Half size-rise count agreement stays held.

Local seal commit `df6d86893e842a2109fe9ba40007cc178e97bd44`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen did not run. The next class stays unopened.
