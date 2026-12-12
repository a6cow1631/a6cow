# quote-close-step-half-window-half-up-count-agree-proxy-shock-htf — Track 2 Q2IU

整理時間：2026-12-13 01:21（香港時間 UTC+8）  
Branch：`cursor/q2iu-quote-close-step-half-window-half-up-count-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local desk seal ZERO_FAMILY_EXHAUSTED 0/24.  
Do not merge.

## 上游
- #1227 QCSHWHSCCA：local seal `THICK_EDGE_QCSHWHSCCAHTF_PASS_BELOW_0P61` 1/24. Seal `9a41d79f81d6eb49116d72df09671e40ac3c1112`. Passer about 0.0330%/day, not admitted.
- Accepted head `517b5f4470859ad97276cf861d00cb71dabe1318`.
- This tip merge-base equals that accepted head.
- #1227 stays accepted. Do not replace #1227. Do not reopen half sign-change count agreement. Do not merge #1227.
- #1228 window-range local seal stays accepted. Seal `02f9999329b53f0d3590344035b4762121c678e5`. Accepted head `a50d427dd57aed68fda919b0cda203bb610e9382`. Do not reseal #1228. Do not merge #1228. #1228 is not an ancestor of this tip.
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
Cloud screen did not run and is not the seal. The local desk screen is the screen of record.

Local desk recheck, before the screen, on handed head `89b7bbe8b2acd348f2266e37d0f5575f2c49b82a`. Desk identity remesure matches the standing scores `(1, 1, 0, 1, 1, 1, 0, 1, 1, 1)`. Desk counts period-4 5/5, period-6 5/5, period-8 6/5, period-12 5/5, period-2 5/5, line 11/11, parabola 0/11, two 5/5, flat 0/0, mixed 5/5. Standing written counts differ on period-6, 3/3 versus 5/5. The scores match. Identity-vector match alone is not a hold. Window construction：period-4/6/8/12 `sin(2*pi*t/period)` for t=0..23；period-2 alternates 1/-1；line `t`；parabola `(t-11.5)**2`；two `sin(2*pi*t/6)+sin(2*pi*t/12)`；flat ones；mixed `1.30+0.020*sin(2*pi*t/6)+0.012*sin(2*pi*t/4+0.7)`. Score is the last bar after prepending the first 3 samples, so scoring starts after WIN+2. Counts are taken on the unpadded 24 closes, first 12 and last 12. Handed series matches the written half up-count definition, maxdiff 0. Geometry reprint early 1.0, late 0.21666666666666667, std 0.49976804122463003, n=394. Late stayed below 0.35. Geometry assert passed. GEOM_HOLDS []. Nearest sealed geometry mean abs `0.22588832487309646` versus sealed #1227, Spearman 0.548640, desk inversion 0.082765. Closest held geometry neighbor mean abs `0.2512690355329949` versus held last minimum-step location. Geometry neighbor stayed at or above 0.20. Closest geometry inversion `0.07257930576316227` versus sealed #1169. Locked H4 look=12 formed 263 finite z values and 372 finite levels on the geometry path, 2112 finite EURUSD levels, and 2207 finite XAUUSD levels. EURUSD rolling level n=8272, median 0.255208, std 0.105257, IQR 0.151042, near-median share 0.059236. XAUUSD rolling level n=8269, median 0.256944, std 0.106668, IQR 0.157986, near-median share 0.057081. Nearly constant did not fire. Live H1 maxdiff versus sealed #1169 is 1, EURUSD disagree 1275, XAUUSD disagree 1384. Versus sealed #1227 is 1, EURUSD disagree 2330, XAUUSD disagree 2292. Versus sealed #1166 is 1, EURUSD disagree 2290. Versus sealed #1226 is 1, EURUSD disagree 1851. Smallest measured maxdiff is 0.30381944444444436, EURUSD rolling level versus sealed #1169. Live maxdiff is not 0 versus a sealed or held peer. Standing rescale did not fire. REPRINT_HOLDS []. RESCALE_HOLDS []. NEAR_CONSTANT_HOLDS []. NEIGHBOR_HOLDS []. SCREEN_OK. Wave32 hashes matched. Force fetch false. Public bars were not downloaded.

Local prescreen hits **1／6**. EURUSD H1 Fail n_is=161 e_is=−0.014624 e_oos=−0.252559；Clear n_is=52 e_is=−0.016561 e_oos=−0.482591；Both n_is=166 e_is=−0.067953 e_oos=−0.314033. XAUUSD H1 Fail n_is=165 e_is=−0.180636 e_oos=−0.172884；Clear n_is=55 e_is=+0.169206 e_oos=−0.042146；Both n_is=169 e_is=−0.080897 e_oos=−0.116634. One cell cleared n_is≥50 and e_is>0, so the full 24 opened. No cell passed the standing is-stable gate. Best scanned nonpass proxy is 0.0005607167532818902, about 0.0561%/day, on `GBPUSD-QCSHWHHUCAHTF-H4-QcshwhhucaBoth-L12-M1-R18-TS18`, n_is=121, e_is=−0.106642, e_oos=+0.145371, failed e_is<=0 and IS≪OOS. No cell cleared 0.611%/day.

Status：`THICK_EDGE_QCSHWHHUCAHTF_ZERO_FAMILY_EXHAUSTED` **0／24**. Declared 24. near_0p61_claim=false. success_claim_3y_100x=false. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_qcshwhhuca_seal_run.log`. Local recheck log `research/evidence/_qcshwhhuca_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_quote_close_step_half_window_half_up_count_agree_proxy_shock_htf_2026_12_13/`. Local screen finished 2026-12-13 01:20 HKT.

Runner next family, not opened：`next-class-chosen-at-seal`. This tip does not name the next class. No second class. #1227 stays accepted. #1228 stays accepted. #1223 stays held. #1219 stays held. #1227 was not resealed. #1228 was not resealed. Held classes stay held.

Local seal commit `0d156c895ed7823a80879d32b59f3a5763635c3d`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen did not run. The next class stays unopened. ENABLE=false. ALLOW_SEND=false. Claimable stays 0.2782.
