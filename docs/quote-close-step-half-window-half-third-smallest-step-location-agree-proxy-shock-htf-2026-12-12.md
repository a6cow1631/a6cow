# quote-close-step-half-window-half-third-smallest-step-location-agree-proxy-shock-htf — Track 2 Q2IQ

整理時間：2026-12-12 23:54（香港時間 UTC+8）  
Branch：`cursor/q2iq-quote-close-step-half-window-half-third-smallest-step-location-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local desk seal ZERO_FAMILY_EXHAUSTED 0/24 after a 2/6 prescreen.  
Do not merge.

## 上游
- #1218 QCSHWH2SSLA：local seal `THICK_EDGE_QCSHWH2SSLAHTF_ZERO_FAMILY_EXHAUSTED` 0/24 after local 2/6. Seal `106f60ea372e2b0571498557f398c8fd09276922`.
- Accepted head `a59ff5b46cbe906fdb7f985404b5ab9c3f9ee1e0`.
- This tip merge-base equals that accepted head.
- #1218 stays accepted. Do not replace #1218. Do not reopen half second-smallest-step location agreement.
- #1219 last minimum-step location stays held. Do not reopen it. This tip is not built on held #1219.
- #1216 stays accepted. Do not reopen half smallest-step location agreement.
- Median-step location stays held. Do not reopen it.
- #1214 stays accepted. Do not reopen half first size-turn location agreement.
- #1212 stays accepted. Do not reopen half size-turn count agreement.
- Last size-turn location and size-turn span stay held. Do not reopen last location or span.
- #1210 stays accepted. Do not reopen second-step magnitude agreement.
- Half size-rise count, last-step sign, run-length, sign-run, #1178 order, pop, #1128, floor-isolation, and range-ratio stay held.
- #1128 modal share stays held. Tip `1797b2b1760632bd636d627d14479ff2514034ac` is not an ancestor.
- #1104 head `a3c21dc25f791e8cfe578abafa28146e1768374f` is not an ancestor.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- #1220 stays on the other track and was not resealed. #1217 stays accepted.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half has 11 absolute close steps. The third-smallest-step location is the index of the minimum absolute step after the first and second minimum indices are excluded. The first minimum is `argmin`. That index is set to infinity. The second minimum is the next `argmin`. That index is also set to infinity. The third-smallest location is the remaining `argmin`. A half with fewer than three absolute steps, or whose largest absolute step is at most 1e-12, has location -1.
- The live series is 1 when the two locations are equal, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2. LOOK_H1=24. LOOK_H4=12.
- This is not sealed second-smallest-step location agreement, not sealed smallest-step location agreement, not held last minimum-step location agreement, not median-step location, and not a function of first size-turn location, last size-turn location, size-turn span, or size-turn count. It is not sealed second-step magnitude agreement, not held last-step sign agreement, not a run length, and not a sign-run.

## Gates
- Standing identity windows, written definition：period-4=1 locations 2/2, period-6=1 locations 7/7, period-8=1 locations 5/5, period-12=1 locations 8/8, period-2=1 locations 2/2, line=1 locations 2/2, parabola=0 locations 8/2, flat=1 locations -1/-1, two=1 locations 4/4, mixed=1 locations 4/4. Scores `(1, 1, 1, 1, 1, 1, 0, 1, 1, 1)`.
- Desk identity remesure：period-4=1 locations 5/5, period-6=0 locations 10/7, period-8=0 locations 1/2, period-12=0 locations 9/8, period-2=1 locations 2/2, line=1 locations 2/2, parabola=0 locations 8/2, two=0 locations 5/7, flat=1 locations -1/-1, mixed=1 locations 4/4. Scores `(1, 0, 0, 0, 1, 1, 0, 0, 1, 1)`.
- Desk sealed #1216 identity scores `(1, 1, 1, 1, 1, 1, 0, 1, 1, 1)`. Desk sealed #1218 identity scores `(1, 1, 1, 0, 1, 1, 0, 0, 1, 1)`. The desk third-smallest remesure equals neither sealed vector. Score distance versus desk #1216 is 0.4. Versus desk #1218 is 0.2. Identity reprint hold versus sealed #1216 or sealed #1218 does not fire. Identity-vector match alone is not a hold. The desk window construction was not found on this machine. The standing-window recompute matches the wait note, not the desk remesure.
- The handed live series matches the written definition on the geometry path, maxdiff 0.
- Synthetic maxdiff on the 500-bar identity random walk, seed 3：versus sealed #1218 maxdiff 1, 87 of 474. Versus sealed #1216 maxdiff 1, 80 of 474. Versus sealed #1214 maxdiff 1, 250 of 474. Versus sealed #1212 maxdiff 1, 132 of 474. Versus sealed #1210 maxdiff 1, 112 of 474. Versus sealed #1166 maxdiff 1, 109 of 474.
- Forty named paths. Twenty-five cleared geometry. Three survived. Survivors：white period-12 amp 0.020 seed 3 nearest mean abs `0.22081218274111675` versus sealed #1218; white period-4 amp 0.010 seed 17 nearest `0.2233502538071066` versus sealed #1218; widest white period-12 amp 0.020 seed 17 nearest mean abs `0.24619289340101522` versus sealed #1218, Spearman ≈0.4269, inversion ≈0.1234. Hash path period-12 amp 0.020 seed 17 cleared geometry and failed rescale inversion 0.0 versus #1210, #1189, and largest-step side, so it is not a survivor.
- Widest survivor versus sealed #1216 mean abs `0.2893401015228426`, complement `0.7106598984771574`. Versus held last minimum-step location mean abs `0.3096446700507614`, complement `0.6903553299492385`. Held last-step sign mean abs `0.4847715736040609`, complement `0.5152284263959391`. Held half size-rise count `0.3553299492385787`. Held half-window absolute-step size persistence `0.3730964467005076`. Held last size-turn location `0.42385786802030456`. Held size-turn span `0.38578680203045684`. Held median-step location `0.29949238578680204`, complement `0.700507614213198`. Complements stayed at or above 0.20. Lowest sealed-peer complement ≈0.3248730964467005 versus refresh intensity.
- Geometry reprint early = 0.675, late ≈0.141667, std ≈0.468327, n=394. Late stayed below 0.35. Geometry assert passed. Handed sealed peers #1218, #1216, #1214, and #1212 match their sealed modules on the geometry path, maxdiff 0. Geometry-path maxdiff versus sealed #1218 is 1, 97 of 394. Versus sealed #1216 is 1, 114 of 394.
- Desk live H1 maxdiff, measured 2026-12-12 23:47 HKT, not a seal：EURUSD finite 8318, XAUUSD finite 8315. Versus sealed #1216 raw maxdiff 1, EURUSD disagree 1260, XAUUSD disagree 1376. Versus sealed #1218 raw maxdiff 1, EURUSD disagree 1342, XAUUSD disagree 1308. Level maxdiff versus those sealed series is not 0. Largest absolute Spearman in that table 0.158895. Inversion closest to a cut 0.382540. EURUSD rolling level n=8272, median 0.125, std ≈0.107783, IQR ≈0.154514, near-median share ≈0.066731. XAUUSD rolling level n=8269, median 0.131944, std ≈0.112657, IQR ≈0.163194, near-median share ≈0.065788. LIVE_MAXDIFF_MEASURED True. REPRINT_HOLDS []. RESCALE_OR_CONSTANT_HOLDS []. HOLD False.
- Standing-window recompute from the handed module on the desk identity paths：period-4=1 locations 5/5, period-6=0 locations 10/7, period-8=0 locations 1/2, period-12=0 locations 9/8, period-2=1 locations 2/2, line=1 locations 2/2, parabola=0 locations 8/2, two=0 locations 5/7, flat=1 locations -1/-1, mixed=1 locations 4/4. Scores `(1, 0, 0, 0, 1, 1, 0, 0, 1, 1)`. That recompute matches the earlier desk remesure and does not match the standing vector `(1, 1, 1, 1, 1, 1, 0, 1, 1, 1)`. Identity-vector match alone is not a hold. The handed series matches the written third-smallest definition, maxdiff 0.
- Local desk recheck, before the screen：geometry reprint early 0.675, late 0.141667, std 0.468327, n=394. Nearest mean abs `0.24619289340101522` versus sealed #1218. Geometry neighbor stayed at or above 0.20. Locked H4 look=12 formed 2112 finite EURUSD levels and 2207 finite XAUUSD levels. Live H1 maxdiff versus sealed #1216 is 1, EURUSD disagree 1260, XAUUSD disagree 1376. Versus sealed #1218 is 1, EURUSD disagree 1342, XAUUSD disagree 1308. Live maxdiff is not 0 versus a sealed series. Standing rescale did not fire. Levels are not nearly constant. RAW_HOLDS []. NEIGHBOR_HOLDS []. SCREEN_OK.
- Wave32 M5 caches matched the standing hashes. Public bars were not downloaded. H1 EURUSD n=8344 and XAUUSD n=8341.

## Screen
Cloud screen did not run and is not the seal. The local desk screen is the screen of record.

Local prescreen hits **2／6**. EURUSD H1 Fail n_is=138 e_is=+0.0818 e_oos=−0.2390；Clear n_is=67 e_is=−0.0616 e_oos=−0.2801；Both n_is=146 e_is=+0.0825 e_oos=−0.2194. XAUUSD H1 Fail n_is=154 e_is=−0.0977 e_oos=+0.3667；Clear n_is=80 e_is=−0.0771 e_oos=−0.2995；Both n_is=163 e_is=−0.0433 e_oos=+0.1555. EURUSD Fail and EURUSD Both have n_is≥50 and e_is>0, so the full 24 opened. GBPUSD and XAGUSD were screened.

Status：`THICK_EDGE_QCSHWH3SSLAHTF_ZERO_FAMILY_EXHAUSTED` **0／24**. Best nonpass proxy ≈**0.1565%/day** on `XAUUSD-QCSHWH3SSLAHTF-H1-Qcshwh3sslaFail-L24-M2-R48-TS48`, n_is=154, e_is=−0.097668, e_oos=+0.366725, proxy 0.0015652968090338496, not admitted. Failed e_is<=0 and IS≪OOS. The two prescreen hits also failed the hard screen. EURUSD H1 Fail failed e_oos<=0 and OOS decay. EURUSD H1 Both failed e_oos<=0 and OOS decay. No cell cleared the hard screen. Any admit below 0.611%/day is rejected. No sealed passer cleared 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_qcshwh3ssla_seal_run.log`. Local recheck log `research/evidence/_qcshwh3ssla_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_quote_close_step_half_window_half_third_smallest_step_location_agree_proxy_shock_htf_2026_12_12/`. Public bars were not downloaded.

Runner next family, not opened：`next-class-chosen-at-seal`. This tip does not name the next class. No second class. #1218 stays accepted. #1219 stays held. #1220 stays accepted and was not resealed. Held classes stay held.

Local seal commit `3e64d19bfea2c3d98b6927be644975d50fd1829a`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen did not run. The next class stays unopened. ENABLE=false. ALLOW_SEND=false. Claimable stays 0.2782.
