# quote-close-step-half-window-half-fourth-smallest-step-location-agree-proxy-shock-htf — Track 2 Q2IR

整理時間：2026-12-13 00:16（香港時間 UTC+8）  
Branch：`cursor/q2ir-quote-close-step-half-window-half-fourth-smallest-step-location-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. This tip is handed for the desk seal.  
Do not merge.

## 上游
- #1221 QCSHWH3SSLA：local seal `THICK_EDGE_QCSHWH3SSLAHTF_ZERO_FAMILY_EXHAUSTED` 0/24 after local 2/6. Seal `3e64d19bfea2c3d98b6927be644975d50fd1829a`.
- Accepted head `35f6f466d8c7d45b5608518e5ffb63038f2b2ad2`.
- This tip merge-base equals that accepted head.
- #1221 stays accepted. Do not replace #1221. Do not reopen half third-smallest-step location agreement.
- #1219 last minimum-step location stays held. Do not reopen it. This tip is not built on held #1219 and is not stacked on #1219.
- #1222 stays on the other track. This tip is not built on #1222.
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
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half has 11 absolute close steps. The fourth-smallest-step location is the index of the minimum absolute step after the first, second, and third minimum indices are excluded. The first minimum is `argmin`. That index is set to infinity. The second and third minima are the next two `argmin` values, each also set to infinity. The fourth-smallest location is the remaining `argmin`. A half with fewer than four absolute steps, or whose largest absolute step is at most 1e-12, has location -1.
- The live series is 1 when the two locations are equal, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2. LOOK_H1=24. LOOK_H4=12.
- This is not sealed third-smallest-step location agreement, not sealed second-smallest-step location agreement, not sealed smallest-step location agreement, not held last minimum-step location agreement, not median-step location, and not a function of first size-turn location, last size-turn location, size-turn span, or size-turn count. It is not sealed second-step magnitude agreement, not held last-step sign agreement, not a run length, and not a sign-run.

## Gates
- Standing identity windows, written definition：period-4=1 locations 3/3, period-6=1 locations 10/10, period-8=1 locations 6/6, period-12=1 locations 9/9, period-2=1 locations 3/3, line=1 locations 3/3, parabola=0 locations 7/3, flat=1 locations -1/-1, two=1 locations 5/5, mixed=1 locations 10/10. Scores `(1, 1, 1, 1, 1, 1, 0, 1, 1, 1)`.
- Desk identity remesure, order period-4, period-6, period-8, period-12, period-2, line, parabola, two equal tones, flat, mixed：period-4=1 locations 3/3, period-6=0 locations 7/10, period-8=0 locations 2/1, period-12=0 locations 8/2, period-2=1 locations 3/3, line=1 locations 3/3, parabola=0 locations 7/3, two=1 locations 1/1, flat=1 locations -1/-1, mixed=1 locations 10/10. Scores `(1, 0, 0, 0, 1, 1, 0, 1, 1, 1)`.
- Same-path desk scores from the sealed modules：sealed #1216 `(1, 1, 1, 1, 1, 1, 0, 1, 1, 1)`, sealed #1218 `(1, 1, 1, 0, 1, 1, 0, 0, 1, 1)`, sealed #1221 `(1, 0, 0, 0, 1, 1, 0, 0, 1, 1)`. The desk fourth-smallest remesure equals none of those sealed vectors. Identity reprint hold versus sealed #1216, sealed #1218, or sealed #1221 does not fire. Identity-vector match alone is not a hold. The desk window construction was not found on this machine. The standing-window recompute matches the wait note, not the desk remesure.
- The handed live series matches the written definition on the geometry path, maxdiff 0.
- Synthetic maxdiff on the 500-bar identity random walk, seed 3：versus sealed #1221 maxdiff 1, 112 of 474. Versus sealed #1218 maxdiff 1, 95 of 474. Versus sealed #1216 maxdiff 1, 102 of 474. Versus sealed #1214 maxdiff 1, 258 of 474. Versus sealed #1212 maxdiff 1, 132 of 474. Versus sealed #1210 maxdiff 1, 118 of 474. Versus sealed #1166 maxdiff 1, 117 of 474.
- Forty named paths. Twenty-five cleared geometry. One survived. Survivor：bins period-12 amp 0.020 seed 0, nearest mean abs `0.20812182741116753` versus sealed #1218, Spearman ≈0.4884, inversion ≈0.0862. Versus sealed #1221 mean abs `0.24111675126903553`, complement `0.7588832487309645`. Versus sealed #1216 mean abs `0.24873096446700507`, complement `0.751269035532995`. Versus held last minimum-step location mean abs `0.2639593908629442`. Held last-step sign `0.4213197969543147`, size-rise count `0.4949238578680203`, size persistence `0.4263959390862944`, last size-turn location `0.49238578680203043`, size-turn span `0.4873096446700508`, median-step location `0.3299492385786802`. Complements stayed at or above 0.20. Lowest sealed-peer complement ≈0.30456852791878175 versus refresh intensity. The closest printed inversion on that path is 0.0111 versus sealed last-two absolute size agreement. That stays above the 0.01 cut, so the rescale hold did not fire.
- Geometry reprint early = 0.575, late = 0.1667, std = 0.4602244449398228, n=394. Late stayed below 0.35. Geometry assert passed. Handed sealed peers #1221, #1218, #1216, #1214, and #1212 match their sealed modules on the geometry path, maxdiff 0. Geometry-path maxdiff versus sealed #1221 is 1, 95 of 394. Versus sealed #1218 is 1, 82 of 394. Versus sealed #1216 is 1, 98 of 394.
- Desk live H1 maxdiff, measured 2026-12-13 00:10 HKT, not a seal：EURUSD finite 8318, XAUUSD finite 8315. Versus sealed #1216 raw maxdiff 1, EURUSD disagree 1296, XAUUSD disagree 1414. Versus sealed #1218 raw maxdiff 1, EURUSD disagree 1396, XAUUSD disagree 1482. Versus sealed #1221 raw maxdiff 1, EURUSD disagree 1318, XAUUSD disagree 1396. Level maxdiff versus those sealed series is not 0. Largest absolute Spearman in that table 0.147565. Inversion closest to a cut 0.369530. EURUSD rolling level n=8272, median 0.149306, std 0.099771, IQR 0.137153, near-median share 0.076161. XAUUSD rolling level n=8269, median 0.156250, std 0.109081, IQR 0.164931, near-median share 0.063732. LIVE_MAXDIFF_MEASURED True. REPRINT_HOLDS []. RESCALE_OR_CONSTANT_HOLDS []. HOLD False.
- H4 look=12 formed 346 finite z values and 372 finite levels on the geometry path.
- Wave32 M5 caches were used by the desk. Public bars were not downloaded on this machine. H1 EURUSD n=8344 and XAUUSD n=8341.

## Screen
Cloud screen did not run and is not the seal. The local desk screen is the screen of record. This tip does not run that screen.

Runner next family, not opened：`next-class-chosen-at-seal`. This tip does not name the next class. No second class. #1221 stays accepted. #1219 stays held. #1222 stays on the other track. Held classes stay held.

Do not merge. Cloud screen did not run. The next class stays unopened. ENABLE=false. ALLOW_SEND=false. Claimable stays 0.2782.
