# quote-close-step-half-window-half-first-size-turn-location-agree-proxy-shock-htf — Track 2 Q2IM

整理時間：2026-12-12 22:44（香港時間 UTC+8）  
Branch：`cursor/q2im-quote-close-step-half-window-half-first-size-turn-location-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Handed for the local desk seal.  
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
- Held last-step sign mean abs ≈0.7157, complement ≈0.2843. Held half size-rise count mean abs ≈0.2386, complement ≈0.7614. Held half-window absolute-step size persistence mean abs ≈0.7411, complement ≈0.2589. All stayed at or above 0.20.
- Wave32 M5 caches are absent. Public bars were not downloaded. Live H1 maxdiff is unmeasured and is neither a pass nor a hold.

## Screen
Cloud screen did not run and is not the seal. `wave23_er_push_v1` and `wave33_is_stable_v1` are absent. The local desk seal is the screen of record. This worker did not run the local seal.

Runner next family, not opened：`next-class-chosen-at-seal`. This tip does not name the next class. No second class. ENABLE=false. ALLOW_SEND=false. Claimable stays 0.2782.
