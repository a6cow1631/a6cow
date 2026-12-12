# quote-close-step-half-window-half-up-count-agree-proxy-shock-htf — Track 2 Q2IU

整理時間：2026-12-13 01:14（香港時間 UTC+8）  
Branch：`cursor/q2iu-quote-close-step-half-window-half-up-count-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. This tip is handed for the desk seal after #1228.  
Do not merge.

## 上游
- #1227 QCSHWHSCCA：local seal `THICK_EDGE_QCSHWHSCCAHTF_PASS_BELOW_0P61` 1/24. Seal `9a41d79f81d6eb49116d72df09671e40ac3c1112`. Passer about 0.0330%/day, not admitted.
- Accepted head `517b5f4470859ad97276cf861d00cb71dabe1318`.
- This tip merge-base equals that accepted head.
- #1227 stays accepted. Do not replace #1227. Do not reopen half sign-change count agreement. Do not merge #1227.
- #1228 window-range stays open. Desk seals #1228 first. Do not merge #1228.
- #1226 stays accepted. Do not reopen half fifth-smallest-step location agreement.
- #1223 fourth-smallest-step location stays held. Do not reopen it. This tip is not built on held #1223 and is not stacked on #1223.
- #1219 last minimum-step location stays held. Do not reopen it. This tip is not built on held #1219 and is not stacked on #1219.
- First and last sign-change location stay closed. No other sign-change location variant.
- Sixth-smallest and seventh-smallest location stay held. The kth-smallest location climb stays stopped.
- Median-step location stays held. Do not reopen it.
- #1169 stays sealed. Do not reopen close-step half-window up-count agreement.
- #1166 stays sealed. Do not reopen close-step half-window sign-change agreement.
- #1221, #1218, and #1216 stay accepted.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half has 11 signed close steps. Drop exact-zero steps on each half. Count the remaining steps that are strictly positive. A half with no remaining step contributes count 0.
- The live series is 1 when the two counts are equal, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2. LOOK_H1=24. LOOK_H4=12.
- This is not sealed #1169. Sealed #1169 splits the 23 close steps into the first 11 and the last 12, then compares those two positive-step counts. This class compares the two 12-close halves.
- This is not sealed #1227 half sign-change count agreement, not a sign-change location, not sealed #1166, not sealed fifth-smallest-step location agreement, not held fourth-smallest-step location agreement, not sealed third-smallest-step location agreement, not sealed second-smallest-step location agreement, not sealed smallest-step location agreement, not held last minimum-step location agreement, not median-step location, not a run length, and not a sign-run.
- The written definition was not retuned to force an identity-vector match.

## Gates
- Standing identity windows, written definition：period-4=1 counts 5/5, period-6=1 counts 3/3, period-8=0 counts 6/5, period-12=1 counts 5/5, period-2=1 counts 5/5, line=1 counts 11/11, parabola=0 counts 0/11, two=1 counts 5/5, flat=1 counts 0/0, mixed=1 counts 5/5. Scores `(1, 1, 0, 1, 1, 1, 0, 1, 1, 1)`. The handed series matches that standing vector, maxdiff 0 on those windows.
- Desk identity remesure, order period-4, period-6, period-8, period-12, period-2, line, parabola, two equal tones, flat, mixed：period-6 counts 5/5. The other counts match the standing counts. Scores `(1, 1, 0, 1, 1, 1, 0, 1, 1, 1)`. The two constructions differ on the period-6 count, both 3 versus both 5. The scores match. Identity-vector match alone is not a hold. The handed series was not retuned.
- The handed live series matches the written definition on the geometry path, maxdiff 0.
- Synthetic maxdiff on the 500-bar identity random walk, seed 3：versus sealed #1169 maxdiff 1, 88 of 474. Versus sealed #1227 maxdiff 1, 120 of 474. Versus sealed #1166 maxdiff 1, 124 of 474. Versus sealed #1173 maxdiff 1, 219 of 474. Versus sealed #1226 maxdiff 1, 121 of 474.
- Forty named paths. Twenty cleared geometry. One survived. Survivor white period-6 amp 0.010 seed 17：early 1.0, late 0.21666666666666667, std 0.49976804122463003. Nearest sealed mean abs `0.22588832487309646` versus sealed #1227, Spearman `0.5486395423041119`, desk inversion `0.08265089475280558`. Versus sealed #1169 mean abs `0.2512690355329949`, Spearman `0.5216665109503138`, desk inversion `0.07244931871053506`. Closest held neighbor mean abs `0.2512690355329949` versus held last minimum-step. Complements stayed at or above 0.20. Desk inversion stayed above 0.01. Rolling-level near-constant and rescale holds did not fire.
- Geometry reprint early = 1.0, late = 0.21666666666666667, std = 0.49976804122463003, n=394. Late stayed below 0.35. Geometry assert passed. The geometry close clock is the white period-6 amp 0.010 seed 17 path, because that is the surviving path. Handed sealed peers #1227, #1169, #1166, and #1226 match their sealed modules on the geometry path, maxdiff 0. Geometry-path maxdiff versus sealed #1227 is 1, 89 of 394. Versus sealed #1169 is 1, 99 of 394. Versus sealed #1166 is 1, 134 of 394. Versus sealed #1226 is 1, 148 of 394.
- Desk live H1 maxdiff, accepted, HOLD false, not a seal：EURUSD finite 8318, XAUUSD finite 8315. Versus sealed #1169 raw maxdiff 1, EURUSD disagree 1275, XAUUSD disagree 1384. Versus sealed #1227 raw maxdiff 1, EURUSD disagree 2330, XAUUSD disagree 2292. Versus sealed #1166 raw maxdiff 1, EURUSD disagree 2290. Versus sealed #1173 raw maxdiff 1, EURUSD disagree 3740. Versus sealed #1226 raw maxdiff 1, EURUSD disagree 1851. Level maxdiff versus those series is not 0. Smallest measured maxdiff is 0.30381944444444436, EURUSD rolling level versus sealed #1169. LIVE_MAXDIFF_MEASURED True. REPRINT_HOLDS []. HOLD False. Desk note：`internal/quote-step-close-step-half-window-half-up-count-agree-live-maxdiff-2026-12-13.md`.
- H4 look=12 formed 263 finite z values and 372 finite levels on the geometry path.
- Wave32 M5 caches were used by the desk for live maxdiff. Public bars were not downloaded on this machine. H1 EURUSD n=8344 and XAUUSD n=8341.

## Screen
Cloud screen did not run and is not the seal. The wrapper import fails here because `a6research.wave23_er_push_v1`, `wave33_is_stable_v1`, and `wave34_family_strats_v1` are absent, and the Wave32 cache path is absent. The local desk screen is the screen of record and has not been run on this tip. Desk seals #1228 first. This class is not sealed in this handoff.

Status stays unsealed. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Runner next family, not opened：`next-class-chosen-at-seal`. This tip does not name the next class. No second class. #1227 stays accepted. #1223 stays held. #1219 stays held.
Do not merge. Cloud screen did not run. The next class stays unopened. ENABLE=false. ALLOW_SEND=false. Claimable stays 0.2782.
