# quote-close-step-half-window-half-smallest-step-location-agree-proxy-shock-htf — Track 2 Q2IN

整理時間：2026-12-12 23:05（香港時間 UTC+8）  
Branch：`cursor/q2in-quote-close-step-half-window-half-smallest-step-location-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local desk seal PRQCSHWHSSLASEEN_FAIL 0/6.  
Do not merge.

## 上游
- #1214 QCSHWFSTLA：local seal `THICK_EDGE_QCSHWFSTLAHTF_ZERO_FAMILY_EXHAUSTED` 0/24. Best nonpass ≈0.0701%/day, not admitted. Seal `94b789fef3cf9d8ed5397ae510b4e90a9491a98f`
- Accepted head `dab077dcbb2d457ffecc2bd75511686353f53914`.
- This tip merge-base equals that accepted head.
- #1214 stays accepted. Do not replace #1214. Do not reopen half first size-turn location agreement.
- #1212 stays accepted. Do not reopen half size-turn count agreement.
- Last size-turn location and size-turn span stay held. Do not reopen last location or span.
- #1210 stays accepted. Do not reopen second-step magnitude agreement.
- Half size-rise count, last-step sign, run-length, sign-run, #1178 order, pop, #1128, floor-isolation, and range-ratio stay held.
- #1128 modal share stays held. Tip `1797b2b1760632bd636d627d14479ff2514034ac` is not an ancestor.
- #1104 head `a3c21dc25f791e8cfe578abafa28146e1768374f` is not an ancestor.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- #1213 stays on the other track. #1215 stays accepted and was not resealed.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half has 11 absolute close steps. The smallest-step location is the first index, among those 11 absolute steps, of the minimum absolute step. A half whose largest absolute step is at most 1e-12 has location -1.
- The live series is 1 when the two locations are equal, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- This is not a function of first size-turn location, last size-turn location, size-turn span, or size-turn count. It is not sealed second-step magnitude agreement, not held last-step sign agreement, not a run length, and not a sign-run.

## Gates
- Identity vector：period-4=1 locations 0/0, period-6=1 locations 1/1, period-8=1 locations 1/1, period-12=1 locations 2/2, period-2=1 locations 0/0, line=1 locations 0/0, parabola=0 locations 10/0, flat=1 locations -1/-1, two=1 locations 1/1, mixed=1 locations 3/3.
- Nearest identity distance 0.1 versus sealed #1214 and sealed #1212. Identity-vector match alone is not a hold. This vector does not match those sealed vectors.
- Synthetic maxdiff versus sealed #1214 is 1, 250 of 474, on the 500-bar identity random walk, seed 3. Versus sealed #1212 maxdiff is 1, 116 of 474. Versus sealed #1210 maxdiff is 1, 110 of 474. Versus sealed #1166 maxdiff is 1, 107 of 474. Versus sealed close-path tortuosity maxdiff ≈0.9993, 474 disagreeing bars.
- The handed sealed #1214 peer matches the sealed #1214 module on the geometry path, maxdiff 0.
- Forty named paths. Twenty cleared geometry. Four survived the neighbor holds.
- Widest survivor：white period-12 amp 0.020 seed 17, scale 0.012, nearest mean abs `0.3197969543147208` versus quote age dispersion.
- Geometry reprint early = 0.7, late ≈0.158333, std ≈0.466398, n=394. Late stayed below 0.35. Handed live series matches the handoff definition, maxdiff 0.
- Versus quote age dispersion, handoff mean abs `0.3197969543147208`. Versus sealed close half-window bin agreement mean abs ≈0.3401, Spearman ≈0.3951, inversion ≈0.1178. Versus sealed #1214 mean abs ≈0.4365. Versus sealed #1212 mean abs ≈0.3477. Versus sealed #1210 mean abs ≈0.3325. Versus sealed #1166 mean abs ≈0.3985.
- Held last-step sign mean abs ≈0.4898, complement ≈0.5102. Held half size-rise count mean abs ≈0.3858. Held half-window absolute-step size persistence mean abs ≈0.3579. Held last size-turn location mean abs ≈0.4391. Held size-turn span mean abs ≈0.3909. Complements stayed at or above 0.20.
- Local geometry recheck matched the handoff reprint. Early 0.7, late 0.15833333333333333, std 0.46639775120142807, n=394. Late stayed below 0.35. Handed live series matches the definition, maxdiff 0. Local nearest mean abs versus quote age dispersion is 0.3197969543147208. Local inversion seed 1216. Versus sealed close half-window bin agreement, local mean abs 0.3401015228426396, Spearman 0.395063, inversion 0.119714. The handoff inversion ≈0.1178 used the cloud seed and is not the desk seal. Versus sealed #1214 mean abs 0.436548. Versus sealed #1212 mean abs 0.347716. Versus sealed #1210 mean abs 0.332487. Versus sealed #1166 mean abs 0.398477. Held last-step sign mean abs 0.489848, complement 0.510152. Held last size-turn location mean abs 0.439086. Held size-turn span mean abs 0.390863. The handoff held half size-rise count mean abs ≈0.3858 was remasured locally at 0.342640. The handoff held half-window absolute-step size persistence mean abs ≈0.3579 was remasured locally at 0.378173. Both local figures stayed at or above 0.20. GEOM_HOLDS [].
- Local H1 maxdiff was remasured before the screen. EURUSD live maxdiff versus sealed #1214 is 1, finite 8318, disagree 4097. XAUUSD live maxdiff versus sealed #1214 is 1, finite 8315, disagree 4107. The live series does not reprint sealed #1214, sealed #1212, sealed #1210, sealed #1166, held last size-turn location, held size-turn span, or held half-window absolute-step size persistence. Identity vector is not all ones. The identity vector matches the desk rebuild of held half-window absolute-step size persistence. That vector match is not a hold. Synthetic walk maxdiff versus sealed #1214 is 1, 250 of 474. Kept sealed #1214 peer matches the sealed #1214 module, maxdiff 0.
- Wave32 M5 caches matched the standing hashes. Public bars were not downloaded. H1 EURUSD n=8344 and XAUUSD n=8341. Rolling level is not nearly constant. RAW_HOLDS []. NEIGHBOR_HOLDS []. H4 LOOK=12 formed 2112 finite EURUSD levels and 2207 finite XAUUSD levels.

## Screen
Cloud screen did not run and is not the seal. The local desk screen is the screen of record.

Local prescreen hits **0／6**. EURUSD H1 Fail n_is=135 e_is=−0.0797 e_oos=−0.0936；Clear n_is=74 e_is=−0.2143 e_oos=−0.7896；Both n_is=152 e_is=−0.1331 e_oos=−0.2055. XAUUSD H1 Fail n_is=127 e_is=−0.2295 e_oos=+0.1643；Clear n_is=40 e_is=−0.1735 e_oos=+0.2211；Both n_is=140 e_is=−0.2266 e_oos=+0.2649. No cell has n_is≥50 and e_is>0. Full 24 stayed closed. GBPUSD and XAGUSD were not screened.

Status：`THICK_EDGE_QCSHWHSSLAHTF_PRQCSHWHSSLASEEN_FAIL` **0／6**. Best nonpass proxy ≈**0.1007%/day** on `XAUUSD-QCSHWHSSLAHTF-H1-QcshwhsslaBoth-L24-M2-R48-TS48`, n_is=140, e_is=−0.226583, e_oos=+0.264889, proxy 0.0010067258405277262, not admitted. Closest nonpass by the runner closeness score is the same cell, failed e_is<=0 and IS≪OOS. No cell cleared the hard screen. Any admit below 0.611%/day is rejected. No sealed passer cleared 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_qcshwhssla_seal_run.log`. Local recheck log `research/evidence/_qcshwhssla_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_quote_close_step_half_window_half_smallest_step_location_agree_proxy_shock_htf_2026_12_12/`. Public bars were not downloaded.

Runner next family, not opened：`next-class-chosen-at-seal`. This tip does not name the next class. No second class. #1214 stays accepted. #1215 stays accepted and was not resealed. Held classes stay held.

Local seal commit `da4430eb8388cfd07370a6c9f8b7bc41749068e9`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen did not run. The next class stays unopened. ENABLE=false. ALLOW_SEND=false. Claimable stays 0.2782.
