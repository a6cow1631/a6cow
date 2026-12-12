# quote-close-step-half-window-half-last-minimum-step-location-agree-proxy-shock-htf — Track 2 Q2IP

整理時間：2026-12-12 23:30（香港時間 UTC+8）  
Branch：`cursor/q2ip-quote-close-step-half-window-half-last-minimum-step-location-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate.  
Do not merge. The desk is free.

## 上游
- #1218 QCSHWH2SSLA：local seal `THICK_EDGE_QCSHWH2SSLAHTF_ZERO_FAMILY_EXHAUSTED` 0/24 after local 2/6. Best nonpass ≈0.0941%/day, not admitted. Seal `106f60ea372e2b0571498557f398c8fd09276922`
- Accepted head `a59ff5b46cbe906fdb7f985404b5ab9c3f9ee1e0`.
- This tip merge-base equals that accepted head.
- #1218 stays accepted. Do not replace #1218. Do not reopen half second-smallest-step location agreement.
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
- #1217 stays on the other track and was not resealed. #1215 stays accepted.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half has 11 absolute close steps. The last minimum-step location is the last index of the minimum absolute step. A half whose largest absolute step is at most 1e-12 has location -1.
- The live series is 1 when the two locations are equal, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2.
- This is not sealed second-smallest-step location agreement, not sealed smallest-step location agreement, not median-step location, not a function of first size-turn location, last size-turn location, size-turn span, or size-turn count. It is not sealed second-step magnitude agreement, not held last-step sign agreement, not a run length, and not a sign-run.

## Gates
- Identity vector：period-4=1 locations 10/10, period-6=1 locations 10/10, period-8=1 locations 10/10, period-12=1 locations 9/9, period-2=1 locations 10/10, line=1 locations 10/10, parabola=0 locations 10/0, flat=1 locations -1/-1, two=1 locations 10/10, mixed=1 locations 5/5.
- This identity vector matches sealed #1216 and sealed #1218. Identity-vector match alone is not a hold. The handed live series matches this definition.
- Synthetic maxdiff versus sealed #1216 is 0 on the 500-bar identity random walk, seed 3, because that walk has a unique minimum in each half, so the last index and the first index coincide. Versus sealed #1218 maxdiff is 1, 71 of 474. Versus held median-step location maxdiff is 1, 71 of 474. Versus sealed #1214 maxdiff is 1, 250 of 474. Versus sealed #1212 maxdiff is 1, 116 of 474. Versus sealed #1210 maxdiff is 1, 110 of 474. Versus sealed #1166 maxdiff is 1, 107 of 474. Versus sealed close-path tortuosity maxdiff ≈0.9993, 474 disagreeing bars.
- On the geometry survivor path the handed series does not reprint sealed #1216. Geometry maxdiff versus sealed #1216 is 1, 82 of 394. Geometry maxdiff versus sealed #1218 is 1, 79 of 394.
- The handed sealed #1218 peer matches the sealed #1218 module on the geometry path, maxdiff 0. The handed sealed #1216 peer matches the sealed #1216 module, maxdiff 0. The handed sealed #1214 and #1212 peers also match, maxdiff 0.
- Forty named paths. Twenty-five cleared geometry. One survived the neighbor holds.
- Widest survivor：white period-12 amp 0.020 seed 17, scale 0.012, nearest mean abs `0.20050761421319796` versus sealed #1218 second-smallest-step location agreement. Spearman ≈0.5626, inversion ≈0.0601. Versus sealed #1216 mean abs ≈0.2081. Versus held median-step location mean abs ≈0.2030, complement ≈0.7970.
- Geometry reprint early = 0.825, late ≈0.1583, std ≈0.484286, n=394. Late stayed below 0.35. Handed live series matches the handoff definition, maxdiff 0. Geometry assert passed.
- Held last-step sign mean abs ≈0.4188, complement ≈0.5812. Held half size-rise count mean abs ≈0.3096. Held half-window absolute-step size persistence mean abs ≈0.2919. Held last size-turn location mean abs ≈0.3579. Held size-turn span mean abs ≈0.3096. Complements stayed at or above 0.20. Lowest complement mean abs on the survivor path ≈0.3311.
- Live H1 maxdiff is unmeasured. Wave32 caches are absent here. Public bars were not downloaded. Unmeasured live maxdiff is neither a pass nor a hold.

## Screen
Cloud screen did not run and is not the seal. The local desk seal has not been run. The desk is free.

Runner next family, not opened：`next-class-chosen-at-seal`. This tip does not name the next class. No second class. #1218 stays accepted. Held classes stay held.

Do not merge. Cloud screen did not run. ENABLE=false. ALLOW_SEND=false. Claimable stays 0.2782.
