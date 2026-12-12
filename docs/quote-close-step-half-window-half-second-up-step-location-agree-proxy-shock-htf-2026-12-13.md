# quote-close-step-half-window-half-second-up-step-location-agree-proxy-shock-htf — Track 2 Q2IY

整理時間：2026-12-13 03:03（香港時間 UTC+8）  
Branch：`cursor/q2iy-quote-close-step-half-window-half-second-up-step-location-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local desk seal ZERO_FAMILY_EXHAUSTED 0/24.  
Do not merge.

## 上游
- #1236 QCSHWHDSSA：local seal accepted. Seal `7f9aafdab42c9c73ba974d4f7ff0c18c04896399`. Accepted head `ee4c04db0750b1041658b362e76d445a3bd15bb1`.
- This tip merge-base equals that accepted head.
- #1236 stays accepted. Do not reseal #1236. Do not merge #1236.
- #1237 first-to-mean local seal stays accepted. Do not reseal #1237. Do not merge #1237. #1237 is not an ancestor of this tip.
- #1235, #1234, #1233, #1232, #1231, #1229, and #1228 stay accepted.
- #1223 fourth-smallest-step location stays held. This tip is not built on held #1223 and is not stacked on #1223.
- #1219 last minimum-step location stays held. This tip is not built on held #1219 and is not stacked on #1219.
- Last up-step location, first and last down-step location, first and last zero-step, zero-step span, sign-change span, and down-count stay held.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half has 11 signed close steps. Drop exact-zero steps on each half. The second up-step location is the index, among those remaining steps, of the second strictly positive step. A half with fewer than two remaining positive steps has location -1.
- The live series is 1 when the two locations are equal, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2. LOOK_H1=24. LOOK_H4=12.
- This is not sealed #1232 first up-step location, not held last up-step location, not sealed #1236 down-step span, not sealed #1234 up-step span, not held first or last down-step location, not held first or last zero-step, not held zero-step span, not held sign-change span, not sealed half up-count #1229, not held down-count, not sealed half sign-change count #1227, not sealed #1166, and not sealed #1226.

## Gates
- Identity scores `(1, 1, 0, 1, 1, 1, 0, 1, 1, 1)`. Identity-vector match alone is not a hold. Period-6 windows printed 1/1; standing windows printed 3/3. Both pairs agreed, so the score matched.
- The handed live series matches the written definition, maxdiff 0, on the geometry path and on EURUSD and XAUUSD H1. KEPT_PEER_1236 0.0.
- Geometry assert passed. Geometry reprint early 0.875, late 0.25833333333333336, std 0.4962756496868, n=394. Late stayed below 0.35. H4 look=12 formed 298 finite z values and 372 finite levels on the geometry path.
- Four named paths survived every non-maxdiff gate. Geometry clock is white period-6 amp 0.010 seed 3: nearest mean abs `0.2131979695431472` versus held down-count, complement `0.7868020304568528`, Spearman `0.5833743840365783`, desk inversion `0.05841660261337433`.
- Desk live H1 maxdiff rematched the accepted measurement. EURUSD finite 8318, ones 1446, zeros 6872. XAUUSD finite 8315, ones 1595, zeros 6720. Versus sealed #1236 raw maxdiff 1, EURUSD disagree 2409, XAUUSD disagree 2371. Smallest finite overlap maxdiff 0.39409722222222227, XAUUSD rolling level versus half-window absolute last-step size agreement. HOLD false.
- Wave32 M5 caches were used. Public bars were not downloaded. Force fetch false.

## Screen
Cloud screen did not run and is not the seal. The handoff import failure is not a hold. Local desk seal ran on the handed head.

Local prescreen EURUSD+XAUUSD H1, n_is≥50 and e_is>0. One cell cleared that cell gate, so the full 24 ran. The IS-stable gate still failed those cells. Pass 0/24.

- EURUSD Fail n_is=165 e_is=−0.03777229023566418 e_oos=−0.04260147460975623
- EURUSD Clear n_is=76 e_is=−0.3777671354106398 e_oos=−0.658856141395775
- EURUSD Both n_is=173 e_is=−0.08449749630467186 e_oos=−0.13474836726512074
- XAUUSD Fail n_is=156 e_is=−0.11855585832133045 e_oos=+0.05396540600410572
- XAUUSD Clear n_is=53 e_is=+0.36224509321369286 e_oos=−0.5294344723761193
- XAUUSD Both n_is=161 e_is=−0.0503796622649732 e_oos=+0.07289740228300427

Best scanned nonpass proxy is 0.0009368249962526237, about 0.0937%/day, on `XAGUSD-QCSHWHSUSLAHTF-H1-QcshwhsuslaBoth-L24-M2-R48-TS48`, n_is=160, e_is=−0.21936910603957335, e_oos=+0.1910051096030275, not admitted. Any admit below 0.611%/day is rejected. No cell cleared 0.611%/day. Status `THICK_EDGE_QCSHWHSUSLAHTF_ZERO_FAMILY_EXHAUSTED` 0/24.

Local seal commit `9799a3ff57aa41f116c766ad43b481c22d255589`. The following commit records this SHA. The seal commit is not moved.

Runner next family, not opened：`next-class-chosen-at-seal`. This tip does not name the next class. No second class.

Do not merge. Cloud screen did not run. First-to-mean stays closed. ENABLE=false. ALLOW_SEND=false. Claimable stays 0.2782.
