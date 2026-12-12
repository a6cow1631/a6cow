# quote-close-step-half-window-half-fifth-smallest-step-location-agree-proxy-shock-htf — Track 2 Q2IS

整理時間：2026-12-13 00:40（香港時間 UTC+8）  
Branch：`cursor/q2is-quote-close-step-half-window-half-fifth-smallest-step-location-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local desk seal PRESCREEN_FAIL 0/6. Full 24 stayed closed.  
Do not merge.

## 上游
- #1221 QCSHWH3SSLA：local seal `THICK_EDGE_QCSHWH3SSLAHTF_ZERO_FAMILY_EXHAUSTED` 0/24 after local 2/6. Seal `3e64d19bfea2c3d98b6927be644975d50fd1829a`.
- Accepted head `35f6f466d8c7d45b5608518e5ffb63038f2b2ad2`.
- This tip merge-base equals that accepted head.
- #1221 stays accepted. Do not replace #1221. Do not reopen half third-smallest-step location agreement.
- #1223 fourth-smallest-step location stays held. Do not reopen it. This tip is not built on held #1223 and is not stacked on #1223.
- #1219 last minimum-step location stays held. Do not reopen it. This tip is not built on held #1219 and is not stacked on #1219.
- #1218 stays accepted. Do not reopen half second-smallest-step location agreement.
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
- Largest-step location stays closed as the #1189 reprint.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half has 11 absolute close steps. The fifth-smallest-step location is the index of the minimum absolute step after the first, second, third, and fourth minimum indices are excluded. Each of those four `argmin` indices is set to infinity. The fifth-smallest location is the remaining `argmin`. A half with fewer than five absolute steps, or whose largest absolute step is at most 1e-12, has location -1.
- The live series is 1 when the two locations are equal, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2. LOOK_H1=24. LOOK_H4=12.
- This is not held fourth-smallest-step location agreement, not sealed third-smallest-step location agreement, not sealed second-smallest-step location agreement, not sealed smallest-step location agreement, not held last minimum-step location agreement, not median-step location, and not a function of first size-turn location, last size-turn location, size-turn span, or size-turn count. It is not sealed second-step magnitude agreement, not held last-step sign agreement, not a run length, and not a sign-run.
- The written definition was not retuned to force an identity-vector match.

## Gates
- Standing identity windows, written definition：period-4=1 locations 4/4, period-6=1 locations 0/0, period-8=1 locations 9/9, period-12=1 locations 1/1, period-2=1 locations 4/4, line=1 locations 4/4, parabola=0 locations 6/4, two=1 locations 6/6, flat=1 locations -1/-1, mixed=1 locations 6/6. Scores `(1, 1, 1, 1, 1, 1, 0, 1, 1, 1)`. The handed series matches that standing vector, maxdiff 0 on those windows.
- Desk identity remesure, order period-4, period-6, period-8, period-12, period-2, line, parabola, two equal tones, flat, mixed：period-4=1 locations 1/1, period-6=0 locations 5/2, period-8=1 locations 5/5, period-12=1 locations 10/10, period-2=1 locations 4/4, line=1 locations 4/4, parabola=0 locations 6/4, two=1 locations 6/6, flat=1 locations -1/-1, mixed=1 locations 6/6. Scores `(1, 0, 1, 1, 1, 1, 0, 1, 1, 1)`.
- The desk remesure differs from the wait-note standing vector on the period-6 score, and on the period-4, period-6, period-8, and period-12 locations. Identity-vector difference is not a hold. Identity-vector match alone is not a hold. The desk window construction was not found on this machine. The standing-window recompute matches the wait note.
- The handed live series matches the written definition on the geometry path, maxdiff 0.
- Synthetic maxdiff on the 500-bar identity random walk, seed 3：versus sealed #1221 maxdiff 1, 94 of 474. Versus sealed #1218 maxdiff 1, 85 of 474. Versus sealed #1216 maxdiff 1, 82 of 474. Versus held fourth-smallest maxdiff 1, 110 of 474.
- Forty named paths. Twenty cleared geometry. Three survived. Survivor white period-6 amp 0.010 seed 3：nearest sealed mean abs `0.21573604060913706` versus sealed #1221, Spearman `0.5000702883455065`, desk inversion `0.08125765618619844`. Versus held fourth-smallest mean abs `0.20050761421319796`. Versus held last minimum-step location `0.2233502538071066`. Survivor bins period-6 amp 0.010 seed 0：nearest mean abs `0.2639593908629442` versus sealed #1221. Survivor bins period-12 amp 0.020 seed 0：nearest mean abs `0.26649746192893403` versus sealed #1216, desk inversion `0.1343115124153499`. Complements stayed at or above 0.20. Desk inversion stayed above 0.01. Rolling-level near-constant and rescale holds did not fire.
- Geometry reprint early = 0.675, late = 0.25, std = 0.4778386431297139, n=394. Late stayed below 0.35. Geometry assert passed. Handed sealed peers #1221, #1218, #1216, #1214, and #1212 match their sealed modules on the geometry path, maxdiff 0. Geometry-path maxdiff versus sealed #1221 is 1, 106 of 394. Versus sealed #1218 is 1, 119 of 394. Versus sealed #1216 is 1, 105 of 394. Versus held fourth-smallest is 1, 125 of 394.
- Desk live H1 maxdiff, measured 2026-12-13 00:30 HKT, not a seal：EURUSD finite 8318, XAUUSD finite 8315. Versus sealed #1221 raw maxdiff 1, EURUSD disagree 1260, XAUUSD disagree 1353. Versus sealed #1218 raw maxdiff 1, EURUSD disagree 1382, XAUUSD disagree 1371. Versus sealed #1216 raw maxdiff 1, EURUSD disagree 1288, XAUUSD disagree 1401. Versus held fourth-smallest raw maxdiff 1, EURUSD disagree 1354, XAUUSD disagree 1465. Versus held last minimum-step raw maxdiff 1, EURUSD disagree 1326, XAUUSD disagree 1401. Versus held median-step raw maxdiff 1, EURUSD disagree 1365, XAUUSD disagree 1376. Level maxdiff versus those series is not 0. Smallest measured maxdiff in the full comparison set is 0.399306. LIVE_MAXDIFF_MEASURED True. REPRINT_HOLDS []. RESCALE_HOLDS_1189 []. NEAR_CONSTANT_HOLDS []. HOLD False. Desk note：`internal/quote-step-close-step-half-window-half-fifth-smallest-step-location-agree-live-maxdiff-2026-12-13.md`.
- H4 look=12 formed 341 finite z values and 372 finite levels on the geometry path.
- Wave32 M5 caches were used by the desk. Public bars were not downloaded on this machine. H1 EURUSD n=8344 and XAUUSD n=8341.

## Screen
Cloud screen did not run and is not the seal. The local desk screen is the screen of record.

Local desk recheck, before the screen, on handed head `5df86615ceeeaa0186df2b492a98b39db121016c`. Desk identity remesure matches the earlier desk vector `(1, 0, 1, 1, 1, 1, 0, 1, 1, 1)`. Standing vector stays `(1, 1, 1, 1, 1, 1, 0, 1, 1, 1)`. Identity-vector difference is not a hold. Window construction：period-4/6/8/12 `sin(2*pi*t/period)` for t=0..23；period-2 alternates 1/-1；line `t`；parabola `(t-11.5)**2`；two `sin(2*pi*t/6)+sin(2*pi*t/12)`；flat ones；mixed `1.30+0.020*sin(2*pi*t/6)+0.012*sin(2*pi*t/4+0.7)`. Score is the last bar after prepending the first 3 samples, so scoring starts after WIN+2. Locations are taken on the unpadded 24 closes. Handed series matches the written fifth-smallest definition, maxdiff 0. Geometry reprint early 0.675, late 0.25, std 0.4778386431297139, n=394. Late stayed below 0.35. Geometry assert passed. GEOM_HOLDS []. Nearest geometry mean abs `0.26649746192893403` versus sealed #1216. Geometry neighbor stayed at or above 0.20. Closest geometry inversion `0.12206988058381248` versus sealed #1173. Held fourth-smallest geometry inversion `0.220102`, mean abs `0.317259`. Locked H4 look=12 formed 2112 finite EURUSD levels and 2207 finite XAUUSD levels. EURUSD rolling level n=8272, median 0.142361, std 0.089090, IQR 0.126736, near-median share 0.095745. XAUUSD rolling level n=8269, median 0.144097, std 0.101378, IQR 0.149306, near-median share 0.062402. Nearly constant did not fire. Live H1 maxdiff versus sealed #1221 is 1, EURUSD disagree 1260, XAUUSD disagree 1353. Versus held fourth-smallest is 1, EURUSD disagree 1354, XAUUSD disagree 1465. Versus sealed #1218 is 1, EURUSD disagree 1382, XAUUSD disagree 1371. Versus sealed #1216 is 1, EURUSD disagree 1288, XAUUSD disagree 1401. Versus held last minimum-step is 1, EURUSD disagree 1326, XAUUSD disagree 1401. Versus held median-step is 1, EURUSD disagree 1365, XAUUSD disagree 1376. Live maxdiff is not 0 versus a sealed or held peer. Standing rescale did not fire. RAW_HOLDS []. NEIGHBOR_HOLDS []. SCREEN_OK. Wave32 hashes matched. Force fetch false. Public bars were not downloaded.

Local prescreen hits **0／6**. EURUSD H1 Fail n_is=112 e_is=−0.112126；Clear n_is=69 e_is=−0.293769；Both n_is=122 e_is=−0.011893. XAUUSD H1 Fail n_is=136 e_is=−0.276817；Clear n_is=86 e_is=−0.011923；Both n_is=146 e_is=−0.153589. No cell has n_is≥50 and e_is>0, so the full 24 stayed closed. GBPUSD and XAGUSD were not scanned.

Status：`THICK_EDGE_QCSHWH5SSLAHTF_PRQCSHWH5SSLASEEN_FAIL` **0／6**. Declared 24. Best scanned nonpass proxy ≈**0.1304%/day** on `XAUUSD-QCSHWH5SSLAHTF-H1-Qcshwh5sslaFail-L24-M2-R48-TS48`, n_is=136, e_is=−0.276817, e_oos=+0.318589, proxy 0.0013039554923671862, not admitted. Failed e_is<=0 and IS≪OOS. Any admit below 0.611%/day is rejected. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_qcshwh5ssla_seal_run.log`. Local recheck log `research/evidence/_qcshwh5ssla_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_quote_close_step_half_window_half_fifth_smallest_step_location_agree_proxy_shock_htf_2026_12_13/`. Local screen finished 2026-12-13 00:39 HKT.

Runner next family, not opened：`next-class-chosen-at-seal`. This tip does not name the next class. No second class. #1221 stays accepted. #1223 stays held. #1219 stays held. #1225, #1222, and #1221 were not resealed. Held classes stay held.

Local seal commit `a411dc2e06e5139a8ff0c7d37cbf231401b20fb7`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen did not run. The next class stays unopened. ENABLE=false. ALLOW_SEND=false. Claimable stays 0.2782.
