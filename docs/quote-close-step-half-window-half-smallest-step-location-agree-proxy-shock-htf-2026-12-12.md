# quote-close-step-half-window-half-smallest-step-location-agree-proxy-shock-htf — Track 2 Q2IN

整理時間：2026-12-12 23:05（香港時間 UTC+8）  
Branch：`cursor/q2in-quote-close-step-half-window-half-smallest-step-location-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate.  
Do not merge. Queued behind the #1215 desk seal.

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
- #1213 stays on the other track. #1215 stays on the desk seal.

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
- Live H1 maxdiff is unmeasured. Wave32 caches are absent here. Public bars were not downloaded. Unmeasured live maxdiff is neither a pass nor a hold.

## Screen
Cloud screen did not run and is not the seal. The local desk seal has not been run. This handoff is queued because the desk is sealing #1215.

Runner next family, not opened：`next-class-chosen-at-seal`. This tip does not name the next class. No second class. #1214 stays accepted. Held classes stay held.

Do not merge. Cloud screen did not run. ENABLE=false. ALLOW_SEND=false. Claimable stays 0.2782.
