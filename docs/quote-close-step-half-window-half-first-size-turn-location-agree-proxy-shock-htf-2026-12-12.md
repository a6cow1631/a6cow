# quote-close-step-half-window-half-first-size-turn-location-agree-proxy-shock-htf — Track 2 Q2IM

整理時間：2026-12-12 22:51（香港時間 UTC+8）  
Branch：`cursor/q2im-quote-close-step-half-window-half-first-size-turn-location-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local desk seal ZERO_FAMILY_EXHAUSTED 0/24.  
Do not merge.

## 上游
- #1212 QCSHWSTCA：local seal `THICK_EDGE_QCSHWSTCAHTF_ZERO_FAMILY_EXHAUSTED` 0/24. Best nonpass ≈0.0726%/day, not admitted. Seal `df6d86893e842a2109fe9ba40007cc178e97bd44`
- Accepted head `79adaaedb0d9b4f82f293beee99b0ec20847e8d6`.
- This tip merge-base equals that accepted head.
- #1212 stays accepted. Do not replace #1212. Do not reopen half size-turn count agreement.
- #1210 stays accepted. Do not reopen second-step magnitude agreement.
- #1207 stays sealed. Do not reopen third-last size-change magnitude agreement.
- Half size-rise count, last-step sign, run-length, sign-run, #1178 order, pop, #1128, floor-isolation, and range-ratio stay held.
- #1128 modal share stays held. Tip `1797b2b1760632bd636d627d14479ff2514034ac` is not an ancestor.
- #1104 head `a3c21dc25f791e8cfe578abafa28146e1768374f` is not an ancestor.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- #1213 stays on the other track.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half has 11 absolute close steps and 10 consecutive size changes. Size changes of at most 1e-12 are dropped. A size turn is a sign change among the remaining size-change signs. The first size-turn location is the index, among those remaining signs, of the first such sign change. A half with fewer than two nonzero size changes, or with no sign change, has location -1.
- The live series is 1 when the two locations are equal, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- This is not sealed half size-turn count agreement, not sealed second-step magnitude agreement, not sealed close-step sign-change agreement, not held half size-rise count agreement, not last-step sign agreement, not a run length, and not a sign-run.

## Gates
- Identity vector is all ones. Period-4, period-2, line, parabola, and flat have first size-turn location -1 in both halves. Period-6, period-8, two equal tones, and mixed have location 0 in both halves. Period-12 has location 1 in both halves.
- That vector matches sealed #1212. Identity-vector match alone is not a hold.
- Synthetic maxdiff versus sealed #1212 is 1, 240 of 474, on the 500-bar identity random walk, seed 3. Versus sealed #1210 maxdiff is 1, 254 of 474. Versus sealed #1166 maxdiff is 1, 253 of 474. Versus sealed close-path tortuosity maxdiff ≈0.9950, 474 disagreeing bars.
- The handed sealed #1212 peer matches the sealed #1212 module on the geometry path, maxdiff 0.
- Forty named paths. Eight cleared geometry. Eight survived the neighbor holds.
- The two widest survivors tie. White period-8 amp 0.010 seed 17 and white period-8 amp 0.020 seed 17 both have nearest mean abs 0.233502538071066 versus sealed close half-window bin agreement. The handed path is white period-8 amp 0.020 seed 17, scale 0.012.
- Geometry reprint early = 1.0, late ≈0.341667, std ≈0.458036, n=394. Late stayed below 0.35. Handed live series matches the handoff definition, maxdiff 0.
- Versus sealed close half-window bin agreement, handoff mean abs 0.233502538071066, Spearman ≈0.5344, inversion ≈0.0619. Versus sealed #1212 mean abs ≈0.2487. Versus sealed #1210 mean abs ≈0.2640. Versus sealed #1166 mean abs ≈0.3756.
- Held last-step sign mean abs ≈0.7157, complement ≈0.2843. The handoff held half size-rise count mean abs was ≈0.2386. The local desk remeasure on the handed path is mean abs 0.454315, Spearman ≈0.217985, inversion ≈0.256726. Complement mean abs 0.545685. Held half-window absolute-step size persistence handoff mean abs ≈0.7411. Local change-size persistence mean abs ≈0.277449. All stayed at or above 0.20.
- Local geometry recheck matched the handoff reprint. Early 1.0, late 0.3416666666666667, std 0.45803569363372915, n=394. Late stayed below 0.35. Handed live series matches the definition, maxdiff 0. Versus sealed close half-window bin agreement, local mean abs 0.233502538071066, Spearman 0.5343728175209894, inversion 0.062331. Local nearest mean abs stayed at or above 0.20. Versus sealed #1212 mean abs 0.248731. Versus sealed #1210 mean abs 0.263959. Versus sealed #1166 mean abs 0.375635. GEOM_HOLDS []. Local inversion seed 1214.
- Local H1 maxdiff was remasured before the screen. EURUSD live maxdiff versus sealed #1212 is 1, finite 8318, disagree 4061. XAUUSD live maxdiff versus sealed #1212 is 1, finite 8315, disagree 4018. The live series does not reprint sealed #1212, sealed #1210, sealed #1166, sealed close half-window bin agreement, or held half size-rise count agreement. Identity vector is all ones and matches sealed #1212. That vector match is not a hold. Synthetic walk maxdiff versus sealed #1212 is 1, 240 of 474.
- Wave32 M5 caches matched the standing hashes. Public bars were not downloaded. H1 EURUSD n=8344 and XAUUSD n=8341. Rolling level is not nearly constant. RAW_HOLDS []. NEIGHBOR_HOLDS []. H4 LOOK=12 formed 2112 finite EURUSD levels and 2207 finite XAUUSD levels.

## Screen
Cloud screen did not run and is not the seal. The local desk screen is the screen of record.

Local prescreen hits **2／6**. EURUSD H1 Fail n_is=74 e_is=−0.0166 e_oos=−0.1132；Clear n_is=4 e_is=−1.1600 e_oos=+1.8400；Both n_is=74 e_is=−0.0166 e_oos=−0.1132. XAUUSD H1 Fail n_is=82 e_is=+0.1350 e_oos=+0.2926；Clear n_is=4 e_is=+0.4505 e_oos=−1.0495；Both n_is=82 e_is=+0.1350 e_oos=+0.2194. XAUUSD Fail and XAUUSD Both have n_is≥50 and e_is>0, so the full 24 opened. Both admitted cells failed the hard screen on n_is<100. XAUUSD Fail also failed IS≪OOS. Full 24 pass 0/24.

Status：`THICK_EDGE_QCSHWFSTLAHTF_ZERO_FAMILY_EXHAUSTED` **0／24**. Best nonpass proxy ≈**0.0701%/day** on `XAUUSD-QCSHWFSTLAHTF-H1-QcshwfstlaFail-L24-M2-R48-TS48`, n_is=82, e_is=+0.134959, e_oos=+0.292559, proxy 0.0007013443810263946, not admitted. Closest nonpass by the runner closeness score is `XAUUSD-QCSHWFSTLAHTF-H1-QcshwfstlaBoth-L24-M2-R48-TS48`, n_is=82, e_is=+0.134959, e_oos=+0.219389, failed n_is<100. No cell cleared the hard screen. Any admit below 0.611%/day is rejected. No sealed passer cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_qcshwfstla_seal_run.log`. Local recheck log `research/evidence/_qcshwfstla_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_quote_close_step_half_window_half_first_size_turn_location_agree_proxy_shock_htf_2026_12_12/`. Public bars were not downloaded.

Runner next family, not opened：`next-class-chosen-at-seal`. This tip does not name the next class. No second class. #1212 stays accepted. #1213 stays on the other track. #1210 stays accepted. Held classes stay held.

Local seal commit `94b789fef3cf9d8ed5397ae510b4e90a9491a98f`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen did not run. The next class stays unopened. ENABLE=false. ALLOW_SEND=false. Claimable stays 0.2782.
