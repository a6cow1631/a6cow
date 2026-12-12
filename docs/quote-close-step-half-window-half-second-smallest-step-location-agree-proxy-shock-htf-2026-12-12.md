# quote-close-step-half-window-half-second-smallest-step-location-agree-proxy-shock-htf — Track 2 Q2IO

整理時間：2026-12-12 23:11（香港時間 UTC+8）  
Branch：`cursor/q2io-quote-close-step-half-window-half-second-smallest-step-location-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate.  
Do not merge. Queued behind the #1217 desk seal.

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
- #1217 stays on the desk seal. #1215 stays on the other track.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half has 11 absolute close steps. The second-smallest-step location is the index of the minimum absolute step after the first minimum index is excluded. A half with fewer than two absolute steps, or whose largest absolute step is at most 1e-12, has location -1.
- The live series is 1 when the two locations are equal, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- This is not sealed smallest-step location agreement, not median-step location, not a function of first size-turn location, last size-turn location, size-turn span, or size-turn count. It is not sealed second-step magnitude agreement, not held last-step sign agreement, not a run length, and not a sign-run.

## Gates
- Identity vector：period-4=1 locations 1/1, period-6=1 locations 4/4, period-8=1 locations 2/2, period-12=1 locations 3/3, period-2=1 locations 1/1, line=1 locations 1/1, parabola=0 locations 9/1, flat=1 locations -1/-1, two=1 locations 10/10, mixed=1 locations 5/5.
- This identity vector matches sealed #1216. Identity-vector match alone is not a hold.
- Synthetic maxdiff versus sealed #1216 is 1, 71 of 474, on the 500-bar identity random walk, seed 3. Versus sealed #1214 maxdiff is 1, 261 of 474. Versus sealed #1212 maxdiff is 1, 131 of 474. Versus sealed #1210 maxdiff is 1, 103 of 474. Versus sealed #1166 maxdiff is 1, 98 of 474. Versus held median-step location maxdiff is 1, 70 of 474. Versus sealed close-path tortuosity maxdiff ≈0.9993, 474 disagreeing bars.
- The handed sealed #1216 peer matches the sealed #1216 module on the geometry path, maxdiff 0.
- Forty named paths. Twenty cleared geometry. Two survived the neighbor holds.
- Widest survivor：white period-12 amp 0.020 seed 17, scale 0.012, nearest mean abs `0.26649746192893403` versus sealed #1216 smallest-step location agreement. Spearman ≈0.3762, inversion ≈0.1527.
- Geometry reprint early = 0.675, late = 0.075, std ≈0.456916, n=394. Late stayed below 0.35. Handed live series matches the handoff definition, maxdiff 0. Geometry assert passed.
- Versus sealed #1214 mean abs ≈0.4289, Spearman ≈0.3447, inversion ≈0.0924. Versus sealed #1212 mean abs ≈0.3655. Versus sealed #1210 mean abs ≈0.3503. Versus sealed #1166 mean abs ≈0.2995. Versus sealed close half-window bin agreement mean abs ≈0.3173.
- Held last-step sign mean abs ≈0.4873, complement ≈0.5127. Held half size-rise count mean abs ≈0.3528. Held half-window absolute-step size persistence mean abs ≈0.3452. Held last size-turn location mean abs ≈0.4061. Held size-turn span mean abs ≈0.3376. Complements stayed at or above 0.20.
- Live H1 maxdiff is unmeasured. Wave32 caches are absent here. Public bars were not downloaded. Unmeasured live maxdiff is neither a pass nor a hold.

## Screen
Cloud screen did not run and is not the seal. The local desk seal has not been run. This handoff is queued because the desk is sealing #1217.

Runner next family, not opened：`next-class-chosen-at-seal`. This tip does not name the next class. No second class. #1216 stays accepted. Held classes stay held.

Do not merge. Cloud screen did not run. ENABLE=false. ALLOW_SEND=false. Claimable stays 0.2782.
