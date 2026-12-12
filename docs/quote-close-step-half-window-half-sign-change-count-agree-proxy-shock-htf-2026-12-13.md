# quote-close-step-half-window-half-sign-change-count-agree-proxy-shock-htf — Track 2 Q2IT

整理時間：2026-12-13 01:02（香港時間 UTC+8）  
Branch：`cursor/q2it-quote-close-step-half-window-half-sign-change-count-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local desk seal PASS_BELOW_0P61 1/24. The admitted passer stays below 0.611%/day.  
Do not merge.

## 上游
- #1226 QCSHWH5SSLA：local seal `THICK_EDGE_QCSHWH5SSLAHTF_PRQCSHWH5SSLASEEN_FAIL` 0/6. Seal `a411dc2e06e5139a8ff0c7d37cbf231401b20fb7`.
- Accepted head `d331f47af842df7de1e23767c894f699a466cf94`.
- This tip merge-base equals that accepted head.
- #1226 stays accepted. Do not replace #1226. Do not reopen half fifth-smallest-step location agreement.
- #1223 fourth-smallest-step location stays held. Do not reopen it. This tip is not built on held #1223 and is not stacked on #1223.
- #1219 last minimum-step location stays held. Do not reopen it. This tip is not built on held #1219 and is not stacked on #1219.
- Sixth-smallest and seventh-smallest location stay held. The kth-smallest location climb stays stopped.
- Largest size-change location stays held. Do not reopen it.
- #1221 stays accepted. Do not reopen half third-smallest-step location agreement.
- #1218 stays accepted. Do not reopen half second-smallest-step location agreement.
- #1216 stays accepted. Do not reopen half smallest-step location agreement.
- Median-step location stays held. Do not reopen it.
- #1214 stays accepted. Do not reopen half first size-turn location agreement.
- #1212 stays accepted. Do not reopen half size-turn count agreement.
- #1166 stays sealed. Do not reopen close-step half-window sign-change agreement.
- Last size-turn location and size-turn span stay held. Do not reopen last location or span.
- Half size-rise count, last-step sign, run-length, sign-run, #1178 order, pop, #1128, floor-isolation, and range-ratio stay held.
- #1128 modal share stays held. Tip `1797b2b1760632bd636d627d14479ff2514034ac` is not an ancestor.
- #1104 head `a3c21dc25f791e8cfe578abafa28146e1768374f` is not an ancestor.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- Largest-step location stays closed as the #1189 reprint.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half has 11 signed close steps. Drop exact-zero steps on each half. Count sign changes among the remaining steps. A half with fewer than two remaining steps contributes count 0.
- The live series is 1 when the two counts are equal, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2. LOOK_H1=24. LOOK_H4=12.
- This is not sealed #1166. Sealed #1166 splits the 23 close steps into the first 11 and the last 12, then compares those two sign-change counts. This class compares the two 12-close halves.
- This is not sealed fifth-smallest-step location agreement, not held fourth-smallest-step location agreement, not sealed third-smallest-step location agreement, not sealed second-smallest-step location agreement, not sealed smallest-step location agreement, not held last minimum-step location agreement, not median-step location, and not a function of first size-turn location, last size-turn location, size-turn span, or size-turn count. It is not sealed second-step magnitude agreement, not held last-step sign agreement, not a run length, and not a sign-run.
- The written definition was not retuned to force an identity-vector match.

## Gates
- Standing identity windows, written definition：period-4=1 counts 5/5, period-6=1 counts 3/3, period-8=1 counts 3/3, period-12=1 counts 2/2, period-2=1 counts 10/10, line=1 counts 0/0, parabola=1 counts 0/0, two=1 counts 4/4, flat=1 counts 0/0, mixed=1 counts 3/3. Scores `(1, 1, 1, 1, 1, 1, 1, 1, 1, 1)`. The handed series matches that standing vector, maxdiff 0 on those windows.
- Desk identity remesure, order period-4, period-6, period-8, period-12, period-2, line, parabola, two equal tones, flat, mixed：the same counts and scores `(1, 1, 1, 1, 1, 1, 1, 1, 1, 1)`. Identity-vector match alone is not a hold. The handed series was not retuned.
- The handed live series matches the written definition on the geometry path, maxdiff 0.
- Synthetic maxdiff on the 500-bar identity random walk, seed 3：versus sealed #1166 maxdiff 1, 70 of 474. Versus sealed #1226 maxdiff 1, 109 of 474. Versus sealed #1212 maxdiff 1, 159 of 474. Versus held median-step maxdiff 1, 96 of 474.
- Forty named paths. Sixteen cleared geometry. One survived. Survivor white period-6 amp 0.020 seed 3：early 0.8, late 0.13333333333333333, std 0.49854848704453686. Nearest sealed mean abs `0.24111675126903553` versus half-window bin agreement, Spearman `0.524900287262236`, desk inversion `0.08314820691843859`. Versus sealed #1166 mean abs `0.2614213197969543`. Closest held neighbor mean abs `0.22588832487309646` versus held largest size-change location. Complements stayed at or above 0.20. Desk inversion stayed above 0.01. Rolling-level near-constant and rescale holds did not fire.
- Geometry reprint early = 0.8, late = 0.13333333333333333, std = 0.49854848704453686, n=394. Late stayed below 0.35. Geometry assert passed. The geometry close clock is the white period-6 amp 0.020 seed 3 path, because the inherited bins clock left late at 0.5. Handed sealed peers #1166, #1226, #1221, and #1212 match their sealed modules on the geometry path, maxdiff 0. Geometry-path maxdiff versus sealed #1166 is 1, 103 of 394. Versus sealed #1226 is 1, 153 of 394. Versus sealed #1221 is 1, 137 of 394. Versus sealed #1212 is 1, 125 of 394. Versus half-window bin agreement is 1, 95 of 394.
- Desk live H1 maxdiff, accepted, HOLD false, not a seal：EURUSD finite 8318, XAUUSD finite 8315. Versus sealed #1166 raw maxdiff 1, EURUSD disagree 1406, XAUUSD disagree 1356. Versus sealed #1226 raw maxdiff 1, EURUSD disagree 1973, XAUUSD disagree 1895. Versus held median-step raw maxdiff 1, EURUSD disagree 2040, XAUUSD disagree 1909. Versus held sixth-smallest raw maxdiff 1. Versus held seventh-smallest raw maxdiff 1. Versus held largest size-change location raw maxdiff 1. Level maxdiff versus those series is not 0. Smallest named maxdiff is 0.352431, EURUSD rolling level versus sealed #1166. LIVE_MAXDIFF_MEASURED True. REPRINT_HOLDS []. RESCALE_HOLDS []. NEAR_CONSTANT_HOLDS []. HOLD False. Desk note：`internal/quote-step-close-step-half-window-half-sign-change-count-agree-live-maxdiff-2026-12-13.md`.
- H4 look=12 formed 359 finite z values and 372 finite levels on the geometry path.
- Wave32 M5 caches were used by the desk for live maxdiff. Public bars were not downloaded on this machine. H1 EURUSD n=8344 and XAUUSD n=8341.

## Screen
Cloud screen did not run and is not the seal. The local desk screen is the screen of record.

Local desk recheck, before the screen, on handed head `cb6c6ee3b90e3f8117a9baac6952dabe26d53fcf`. Desk identity remesure matches the standing vector `(1, 1, 1, 1, 1, 1, 1, 1, 1, 1)`. Counts period-4 5/5, period-6 3/3, period-8 3/3, period-12 2/2, period-2 10/10, line 0/0, parabola 0/0, two 4/4, flat 0/0, mixed 3/3. Identity-vector match alone is not a hold. Window construction：period-4/6/8/12 `sin(2*pi*t/period)` for t=0..23；period-2 alternates 1/-1；line `t`；parabola `(t-11.5)**2`；two `sin(2*pi*t/6)+sin(2*pi*t/12)`；flat ones；mixed `1.30+0.020*sin(2*pi*t/6)+0.012*sin(2*pi*t/4+0.7)`. Score is the last bar after prepending the first 3 samples, so scoring starts after WIN+2. Counts are taken on the unpadded 24 closes, first 12 and last 12. Handed series matches the written half sign-change count definition, maxdiff 0. Geometry reprint early 0.8, late 0.13333333333333333, std 0.49854848704453686, n=394. Late stayed below 0.35. Geometry assert passed. GEOM_HOLDS []. Nearest sealed geometry mean abs `0.24111675126903553` versus half-window bin agreement, Spearman 0.524900, desk inversion 0.083148. Closest named geometry neighbor mean abs `0.22588832487309646` versus held largest size-change location. Geometry neighbor stayed at or above 0.20. Closest geometry inversion `0.07088525651399903` versus sealed half-window bin agreement. Locked H4 look=12 formed 359 finite z values and 372 finite levels on the geometry path, 2112 finite EURUSD levels, and 2207 finite XAUUSD levels. EURUSD rolling level n=8272, median 0.269097, std 0.112464, IQR 0.174045, near-median share 0.059840. XAUUSD rolling level n=8269, median 0.260417, std 0.107142, IQR 0.163194, near-median share 0.062644. Nearly constant did not fire. Live H1 maxdiff versus sealed #1166 is 1, EURUSD disagree 1406, XAUUSD disagree 1356. Versus sealed #1226 is 1, EURUSD disagree 1973, XAUUSD disagree 1895. Versus held median-step is 1, EURUSD disagree 2040, XAUUSD disagree 1909. Live maxdiff is not 0 versus a sealed or held peer. Standing rescale did not fire. RAW_HOLDS []. NEIGHBOR_HOLDS []. SCREEN_OK. Wave32 hashes matched. Force fetch false. Public bars were not downloaded.

Local prescreen hits **5／6**. EURUSD H1 Fail n_is=160 e_is=+0.096869 e_oos=−0.177824；Clear n_is=57 e_is=−0.227963 e_oos=−0.200363；Both n_is=161 e_is=+0.049422 e_oos=−0.084673. XAUUSD H1 Fail n_is=163 e_is=+0.015555 e_oos=+0.247604；Clear n_is=50 e_is=+0.234833 e_oos=−0.223133；Both n_is=165 e_is=+0.071525 e_oos=+0.201406. Five cells cleared n_is≥50 and e_is>0, so the full 24 opened. One cell passed the standing is-stable gate：`XAUUSD-QCSHWHSCCAHTF-H4-QcshwhsccaBoth-L12-M1-R18-TS18`, n_is=131, e_is=+0.082154, e_oos=+0.084325, proxy 0.00033039552278795907, about 0.0330%/day. That passer is below 0.611%/day and is not admitted to claimable. Best scanned nonpass proxy is 0.0011292387515976117, about 0.1129%/day, on `XAUUSD-QCSHWHSCCAHTF-H1-QcshwhsccaFail-L24-M2-R48-TS48`, n_is=163, e_is=+0.015555, e_oos=+0.247604, failed e_is_knife<0.03 and IS≪OOS. No cell cleared 0.611%/day.

Status：`THICK_EDGE_QCSHWHSCCAHTF_PASS_BELOW_0P61` **1／24**. Declared 24. near_0p61_claim=false. success_claim_3y_100x=false. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_qcshwhscca_seal_run.log`. Local recheck log `research/evidence/_qcshwhscca_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_quote_close_step_half_window_half_sign_change_count_agree_proxy_shock_htf_2026_12_13/`. Local screen finished 2026-12-13 01:01 HKT.

Runner next family, not opened：`next-class-chosen-at-seal`. This tip does not name the next class. No second class. #1226 stays accepted. #1223 stays held. #1219 stays held. #1226 was not resealed. Held classes stay held.

Local seal commit `9a41d79f81d6eb49116d72df09671e40ac3c1112`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen did not run. The next class stays unopened. ENABLE=false. ALLOW_SEND=false. Claimable stays 0.2782.
