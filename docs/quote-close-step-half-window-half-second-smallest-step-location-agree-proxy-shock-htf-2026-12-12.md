# quote-close-step-half-window-half-second-smallest-step-location-agree-proxy-shock-htf — Track 2 Q2IO

整理時間：2026-12-12 23:40（香港時間 UTC+8）  
Branch：`cursor/q2io-quote-close-step-half-window-half-second-smallest-step-location-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local desk seal ZERO_FAMILY_EXHAUSTED 0/24 after a 2/6 prescreen.  
Do not merge.

## 上游
- #1216 QCSHWHSSLA：local seal `THICK_EDGE_QCSHWHSSLAHTF_PRQCSHWHSSLASEEN_FAIL` 0/6. Best nonpass ≈0.1007%/day, not admitted. Seal `da4430eb8388cfd07370a6c9f8b7bc41749068e9`
- Accepted head `339c1d3d5c7c0ae10a95df8cae99fe918ae644e6`.
- This tip merge-base equals that accepted head.
- #1216 stays accepted. Do not replace #1216. Do not reopen half smallest-step location agreement.
- Median-step location stays held. Do not reopen it.
- #1214 stays accepted. Do not reopen half first size-turn location agreement.
- #1212 stays accepted. Do not reopen half size-turn count agreement.
- Last size-turn location and size-turn span stay held. Do not reopen last location or span.
- #1210 stays accepted. Do not reopen second-step magnitude agreement.
- Half size-rise count, last-step sign, run-length, sign-run, #1178 order, pop, #1128, floor-isolation, and range-ratio stay held.
- #1128 modal share stays held. Tip `1797b2b1760632bd636d627d14479ff2514034ac` is not an ancestor.
- #1104 head `a3c21dc25f791e8cfe578abafa28146e1768374f` is not an ancestor.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- #1217 stays on the other track and was not resealed. #1215 stays accepted.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half has 11 absolute close steps. The second-smallest-step location is the index of the minimum absolute step after the first minimum index is excluded. A half with fewer than two absolute steps, or whose largest absolute step is at most 1e-12, has location -1.
- The live series is 1 when the two locations are equal, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2. LOOK_H1=24. LOOK_H4=12.
- This is not sealed smallest-step location agreement, not median-step location, not a function of first size-turn location, last size-turn location, size-turn span, or size-turn count. It is not sealed second-step magnitude agreement, not held last-step sign agreement, not a run length, and not a sign-run.

## Gates
- Local identity scores and locations：period-4=1 locations 7/7, period-6=1 locations 4/4, period-8=1 locations 6/6, period-12=0 locations 2/9, period-2=1 locations 1/1, line=1 locations 1/1, parabola=0 locations 9/1, flat=1 locations -1/-1, two=0 locations 7/5, mixed=1 locations 5/5.
- IDENTITY_MISMATCH []. The handed live series matches the desk rebuild of the definition. The handoff said the identity vector matches sealed #1216, period-12 scores 1 locations 3/3, and two-tone scores 1 locations 10/10. The local remesure does not match those handoff figures. Identity-vector match alone is not a hold. IDENTITY_VECTOR_MATCHES_1216 False. IDENTITY_REPRINTS []. The local identity vector does not match sealed #1216.
- Synthetic maxdiff versus sealed #1216 is 1, 71 of 474, on the 500-bar identity random walk, seed 3. Versus held median-step location maxdiff is 1, 70 of 474. Versus sealed #1214 maxdiff is 1, 261 of 474. Versus sealed #1212 maxdiff is 1, 131 of 474. Versus sealed #1210 maxdiff is 1, 103 of 474. Versus sealed #1166 maxdiff is 1, 98 of 474. Versus sealed close-path tortuosity maxdiff ≈0.9993, 474 disagreeing bars.
- The handed sealed #1216 peer matches the sealed #1216 module on the geometry path, maxdiff 0.
- Geometry reprint early = 0.675, late = 0.075, std ≈0.456916, n=394. Late stayed below 0.35. Handed live series matches the definition, maxdiff 0. Geometry assert passed.
- Local nearest mean abs `0.2131979695431472` versus held median-step location. The handoff nearest mean abs `0.26649746192893403` versus sealed #1216 matches the local remesure of that pair. Both stayed at or above 0.20. Local inversion seed 1218. Versus sealed #1216 Spearman ≈0.3762, inversion ≈0.1596. The handoff inversion ≈0.1527 used the cloud seed and is not the desk seal.
- Versus sealed #1214 mean abs ≈0.4289. Versus sealed #1212 ≈0.3655. Versus sealed #1210 ≈0.3503. Versus sealed #1166 ≈0.2995. Versus sealed close half-window bin agreement ≈0.3173. Versus held median-step location ≈0.2132, complement ≈0.7868.
- Held last-step sign mean abs ≈0.4873, complement ≈0.5127. Held half size-rise count ≈0.3249. The handoff size-rise figure ≈0.3528 was remasured. Held half-window absolute-step size persistence ≈0.3401. The handoff persistence figure ≈0.3452 was remasured. Held last size-turn location ≈0.4061. Held size-turn span ≈0.3376. Complements stayed at or above 0.20. GEOM_HOLDS [].
- Local H1 maxdiff was measured before the screen. EURUSD live maxdiff versus sealed #1216 is 1, finite 8318, disagree 1362. XAUUSD live maxdiff versus sealed #1216 is 1, finite 8315, disagree 1436. Versus held median-step location EURUSD disagree 1447, XAUUSD disagree 1357. The live series does not reprint sealed #1216, held median-step location, sealed #1214, sealed #1212, sealed #1210, or sealed #1166.
- Wave32 M5 caches matched the standing hashes. Public bars were not downloaded. H1 EURUSD n=8344 and XAUUSD n=8341. Rolling level is not nearly constant. RAW_HOLDS []. NEIGHBOR_HOLDS []. H4 LOOK=12 formed 2112 finite EURUSD levels and 2207 finite XAUUSD levels.

## Screen
Cloud screen did not run and is not the seal. The local desk screen is the screen of record.

Local prescreen hits **2／6**. EURUSD H1 Fail n_is=139 e_is=+0.0380 e_oos=+0.0690；Clear n_is=78 e_is=−0.1692 e_oos=−0.7396；Both n_is=163 e_is=−0.1734 e_oos=−0.1904. XAUUSD H1 Fail n_is=153 e_is=−0.0599 e_oos=+0.1415；Clear n_is=67 e_is=+0.1097 e_oos=−0.3370；Both n_is=169 e_is=−0.0763 e_oos=−0.0274. EURUSD Fail and XAUUSD Clear have n_is≥50 and e_is>0, so the full 24 opened. GBPUSD and XAGUSD were screened.

Status：`THICK_EDGE_QCSHWH2SSLAHTF_ZERO_FAMILY_EXHAUSTED` **0／24**. Best nonpass proxy ≈**0.0941%/day** on `XAUUSD-QCSHWH2SSLAHTF-H4-Qcshwh2sslaBoth-L12-M1-R18-TS18`, n_is=89, e_is=+0.115673, e_oos=+0.365578, proxy 0.0009406695254179319, not admitted. Failed n_is<100 and IS≪OOS. The two prescreen hits also failed the hard screen. EURUSD H1 Fail failed IS≪OOS. XAUUSD H1 Clear failed n_is<100 and e_oos<=0. No cell cleared the hard screen. Any admit below 0.611%/day is rejected. No sealed passer cleared 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_qcshwh2ssla_seal_run.log`. Local recheck log `research/evidence/_qcshwh2ssla_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_quote_close_step_half_window_half_second_smallest_step_location_agree_proxy_shock_htf_2026_12_12/`. Public bars were not downloaded.

Runner next family, not opened：`next-class-chosen-at-seal`. This tip does not name the next class. No second class. #1216 stays accepted. #1217 stays accepted and was not resealed. Held classes stay held.

Local seal commit `106f60ea372e2b0571498557f398c8fd09276922`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen did not run. The next class stays unopened. ENABLE=false. ALLOW_SEND=false. Claimable stays 0.2782.
