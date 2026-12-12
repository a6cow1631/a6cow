# quote-close-step-half-window-half-first-up-step-location-agree-proxy-shock-htf — Track 2 Q2IV

整理時間：2026-12-13 01:45（香港時間 UTC+8）  
Branch：`cursor/q2iv-quote-close-step-half-window-half-first-up-step-location-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local desk seal PRESCREEN_FAIL 0/6.  
Do not merge.

## 上游
- #1229 QCSHWHHUCA：local seal `THICK_EDGE_QCSHWHHUCAHTF_ZERO_FAMILY_EXHAUSTED` 0/24. Seal `0d156c895ed7823a80879d32b59f3a5763635c3d`. Best nonpass about 0.0561%/day, not admitted.
- Accepted head `702203fd745b059ffcf278a29d115fe1f532c69f`.
- This tip merge-base equals that accepted head.
- #1229 stays accepted. Do not replace #1229. Do not reopen half up-count agreement. Do not merge #1229.
- #1228 window-range local seal stays accepted. Do not reseal #1228. Do not merge #1228. #1228 is not an ancestor of this tip.
- #1231 last-to-mean local seal stays accepted. Do not reseal #1231. Do not merge #1231. #1231 is not an ancestor of this tip.
- #1227 stays accepted. Do not reopen half sign-change count agreement.
- #1226 stays accepted. Do not reopen half fifth-smallest-step location agreement.
- #1223 fourth-smallest-step location stays held. Do not reopen it. This tip is not built on held #1223 and is not stacked on #1223.
- #1219 last minimum-step location stays held. Do not reopen it. This tip is not built on held #1219 and is not stacked on #1219.
- Half down-count and half zero-step count stay held. Half nonzero-step count stays closed as the same series as zero-step count.
- First and last sign-change location stay closed. No other sign-change location variant.
- Sixth-smallest and seventh-smallest location stay held. The kth-smallest location climb stays stopped.
- Median-step location stays held. Do not reopen it.
- #1169 stays sealed. Do not reopen close-step half-window up-count agreement.
- #1166 stays sealed. Do not reopen close-step half-window sign-change agreement.
- #1221, #1218, and #1216 stay accepted.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half has 11 signed close steps. Drop exact-zero steps on each half. The first up-step location is the index, among those remaining steps, of the first strictly positive step. A half with no remaining positive step has location -1.
- The live series is 1 when the two locations are equal, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2. LOOK_H1=24. LOOK_H4=12.
- This is not a sign-change location. It is not sealed #1229 half up-count agreement, not sealed #1169, not sealed #1227 half sign-change count agreement, not sealed #1166, not sealed fifth-smallest-step location agreement, not held fourth-smallest-step location agreement, not sealed third-smallest-step location agreement, not sealed second-smallest-step location agreement, not sealed smallest-step location agreement, not held last minimum-step location agreement, not median-step location, not a run length, and not a sign-run.
- Last up-step location was not opened.
- The written definition was not retuned to force an identity-vector match.

## Gates
- Standing identity windows, written definition：period-4=1 locations 0/0, period-6=1 locations 0/0, period-8=0 locations 0/2, period-12=1 locations 0/0, period-2=1 locations 1/1, line=1 locations 0/0, parabola=0 locations -1/0, two=1 locations 0/0, flat=1 locations -1/-1, mixed=1 locations 0/0. Scores `(1, 1, 0, 1, 1, 1, 0, 1, 1, 1)`. The handed series matches that standing vector, maxdiff 0 on those windows.
- Desk identity remesure on the accepted maxdiff note matches those locations and scores. Identity-vector match alone is not a hold. The handed series was not retuned.
- The handed live series matches the written definition, maxdiff 0, on the 500-bar identity random walk, seed 3, 474 scored bars, and on the geometry path.
- Synthetic maxdiff on that walk：versus sealed #1229 maxdiff 1, 195 of 474. Versus sealed #1227 maxdiff 1, 201 of 474. Versus sealed #1169 maxdiff 1, 197 of 474. Versus sealed #1166 maxdiff 1, 215 of 474. Versus sealed #1226 maxdiff 1, 188 of 474. Versus sealed #1173 maxdiff 1, 230 of 474. The kept sealed #1229 peer matches the accepted #1229 module, maxdiff 0.
- Forty named paths. Six cleared geometry. One survived. Survivor bins period-6 amp 0.020：early 0.75, late 0.16666666666666666, std 0.49687238452923593. Nearest mean abs `0.23096446700507614` versus held last minimum-step location. Nearest sealed mean abs `0.25380710659898476` versus sealed mid-to-last change magnitude agreement, Spearman `0.4911267480410483`, desk inversion `0.07860422405876952`. Versus sealed #1229 mean abs `0.4010152284263959`. Complements stayed at or above 0.20. Desk inversion stayed above 0.01. Spearman abs stayed below 0.995. Rolling-level near-constant did not fire：n=348, median 0.2916666666666667, std 0.07958419938428331, IQR 0.1545138888888889, near-median share 0.028735632183908046.
- Geometry reprint early = 0.75, late = 0.16666666666666666, std = 0.49687238452923593, n=394. Late stayed below 0.35. Geometry assert passed. The geometry close clock is the bins period-6 amp 0.020 path, because that is the surviving path. Module close clock matches that path, maxdiff about 2e-16. Geometry-path maxdiff versus sealed #1229 is 1.
- Desk live H1 maxdiff, accepted, HOLD false, not a seal：EURUSD finite 8318, XAUUSD finite 8315. Every raw comparison against a named 0/1 peer has maxdiff 1. Versus sealed #1229 raw maxdiff 1, EURUSD disagree 3117, XAUUSD disagree 3239. Smallest measured maxdiff is 0.3506944444444444, XAUUSD rolling level versus held last sign-change location. LIVE_MAXDIFF_MEASURED True. REPRINT_HOLDS []. HOLD False. Desk note：`internal/quote-step-close-step-half-window-half-first-up-step-location-agree-live-maxdiff-2026-12-13.md`.
- H4 look=12 formed 372 finite z values and 372 finite levels on the geometry path.
- Wave32 M5 caches were used by the desk for live maxdiff. Public bars were not downloaded on this machine.

## Screen
Cloud screen did not run and is not the seal. The handoff import failure is not a hold. Local desk seal ran on the handed head. Force fetch false. Public bars were not downloaded. Wave32 hashes matched.

Local prescreen EURUSD+XAUUSD H1, n_is≥50 and e_is>0, admitted 0/6. Full 24 stayed closed. Pass 0/6.

- EURUSD Fail n_is=143 e_is=−0.013930661350696172 e_oos=−0.012256328363945544
- EURUSD Clear n_is=29 e_is=−0.08380725265161064 e_oos=−0.6707036892413378
- EURUSD Both n_is=144 e_is=−0.021889476202427663 e_oos=−0.05771087381849086
- XAUUSD Fail n_is=126 e_is=−0.2371456537041478 e_oos=+0.20711967017561553. Failed e_is≤0 and IS≪OOS is_ratio=−1.145<0.6.
- XAUUSD Clear n_is=20 e_is=+0.04476703702324068 e_oos=−0.4478882690638498. Failed n_is<50 for the prescreen hit rule, n_is<100, e_oos≤0, and OOS decay.
- XAUUSD Both n_is=126 e_is=−0.2371456537041478 e_oos=+0.19058459208334133. Failed e_is≤0 and IS≪OOS is_ratio=−1.244<0.6.

Best scanned nonpass proxy is 0.0009082720634629882, about 0.0908%/day, on `XAUUSD-QCSHWHFUSLAHTF-H1-QcshwhfuslaFail-L24-M2-R48-TS48`, not admitted. Any admit below 0.611%/day is rejected. No cell cleared 0.611%/day. Status `THICK_EDGE_QCSHWHFUSLAHTF_PRQCSHWHFUSLASEEN_FAIL` 0/6.

Local seal commit `a41e8a50d16ea5e3f10e1af264a489f0147fcfe9`. The following commit records this SHA. The seal commit is not moved.

Desk recheck before the screen: identity scores `(1, 1, 0, 1, 1, 1, 0, 1, 1, 1)`. Geometry reprint early 0.75, late 0.16666666666666666. Late below 0.35. Recheck nearest geometry mean abs 0.24111675126903553 versus held largest size-change location. Neighbor stayed at or above 0.20. Live H1 maxdiff not 0. Smallest finite maxdiff 0.3506944444444444, XAUUSD rolling level versus held last sign-change location. SCREEN_OK. HOLD false.

Runner next family, not opened：`next-class-chosen-at-seal`. This tip does not name the next class. No second class. #1229 stays accepted. #1228 stays accepted. #1231 stays accepted. #1223 stays held. #1219 stays held. Held classes stay held.

Do not merge. Cloud screen did not run. The next class stays unopened. ENABLE=false. ALLOW_SEND=false. Claimable stays 0.2782.
