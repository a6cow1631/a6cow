# quote-close-step-half-window-half-second-down-step-location-agree-proxy-shock-htf — Track 2 Q2IZ

整理時間：2026-12-13 03:22（香港時間 UTC+8）  
Branch：`cursor/q2iz-quote-close-step-half-window-half-second-down-step-location-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local desk seal ZERO_FAMILY_EXHAUSTED 0/24.  
Do not merge.

## 上游
- #1238 QCSHWHSUSLA：local seal accepted. Seal `9799a3ff57aa41f116c766ad43b481c22d255589`. Accepted head `5bb89c6e9092a45fae5be6fe1def4e850884b9e0`.
- This tip merge-base equals that accepted head.
- #1238 stays accepted. Do not reseal #1238. Do not merge #1238.
- #1239 change mid-to-mean local seal stays accepted. Do not reseal #1239. Do not merge #1239. #1239 is not an ancestor of this tip.
- #1237 first-to-mean local seal stays accepted. Do not reseal #1237. Do not merge #1237. #1237 is not an ancestor of this tip.
- #1236, #1235, #1234, #1233, #1232, #1231, #1229, and #1228 stay accepted.
- #1223 fourth-smallest-step location stays held. This tip is not built on held #1223 and is not stacked on #1223.
- #1219 last minimum-step location stays held. This tip is not built on held #1219 and is not stacked on #1219.
- Last up-step location, first and last down-step location, first and last zero-step, zero-step span, sign-change span, and down-count stay held.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half has 11 signed close steps. Drop exact-zero steps on each half. The second down-step location is the index, among those remaining steps, of the second strictly negative step. A half with fewer than two remaining negative steps has location -1.
- The live series is 1 when the two locations are equal, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2. LOOK_H1=24. LOOK_H4=12.
- This is not held first or last down-step location, not sealed #1238 second up-step location, not sealed #1236 down-step span, not sealed #1234 up-step span, and not sealed #1232 first up-step location.

## Gates
- Identity scores `(1, 1, 0, 1, 1, 1, 0, 1, 1, 1)`. Identity-vector match alone is not a hold. Period-6 windows printed 3/3; standing windows printed 2/2. Both pairs agreed, so the score matched.
- The handed live series matches the written definition, maxdiff 0, on the geometry path and on EURUSD and XAUUSD H1. KEPT_PEER_1238 0.0.
- Geometry assert passed. Geometry reprint early 0.975, late 0.225, std 0.4999420203957414, n=394. Late stayed below 0.35. H4 look=12 formed 297 finite z values and 372 finite levels on the geometry path.
- One named path survived every non-maxdiff gate. Geometry clock is white period-6 amp 0.010 seed 3: nearest mean abs `0.20558375634517767` versus sealed #1238, complement `0.7944162436548223`, Spearman `0.5951896199938302`, desk inversion `0.06006640507093269`.
- Desk live H1 maxdiff rematched the accepted measurement. EURUSD finite 8318, ones 1572, zeros 6746. XAUUSD finite 8315, ones 1519, zeros 6796. Versus sealed #1238 raw maxdiff 1, EURUSD disagree 1914, XAUUSD disagree 2002. Versus sealed #1236 disagree 2361 and 2291. Versus held first down-step 2532 and 2552. Versus held last down-step 3274 and 3322. Smallest finite overlap maxdiff 0.37847222222222215, EURUSD rolling level versus sealed #1236 down-step span, disagree 8224 of 8272. HOLD false.
- Wave32 M5 caches were used. Public bars were not downloaded. Force fetch false.

## Screen
Cloud screen did not run and is not the seal. The handoff import failure is not a hold. Local desk seal ran on the handed head.

Local prescreen EURUSD+XAUUSD H1, n_is≥50 and e_is>0. Two cells cleared that cell gate, so the full 24 ran. The IS-stable gate still failed those cells. Pass 0/24.

- EURUSD Fail n_is=143 e_is=+0.0411071437042183 e_oos=−0.17584111092371715
- EURUSD Clear n_is=63 e_is=−0.10716975554965108 e_oos=−0.6475266139075453
- EURUSD Both n_is=149 e_is=+0.03300886946109517 e_oos=−0.250061745851876
- XAUUSD Fail n_is=165 e_is=−0.1686827288421882 e_oos=−0.09899794405069506
- XAUUSD Clear n_is=66 e_is=+0.11926707763142841 e_oos=−0.40500970654177243
- XAUUSD Both n_is=169 e_is=−0.14426568869973316 e_oos=−0.11413708595284619

Best scanned nonpass proxy is 0.0007677758305692907, about 0.0768%/day, on `XAUUSD-QCSHWHSDSLAHTF-H4-QcshwhsdslaFail-L12-M1-R18-TS18`, n_is=114, e_is=−0.17453251527829527, e_oos=+0.17505288936979832, not admitted. Any admit below 0.611%/day is rejected. No cell cleared 0.611%/day. Status `THICK_EDGE_QCSHWHSDSLAHTF_ZERO_FAMILY_EXHAUSTED` 0/24.

The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160.

Local seal commit `e27c6e754cf88e8ee0653fad630a786097fd6e6f`. The following commit records this SHA. The seal commit is not moved.

Runner next family, not opened：`next-class-chosen-at-seal`. This tip does not name the next class. No second class.

Do not merge. Cloud screen did not run. First-to-mean stays closed. Mid-to-mean stays closed. ENABLE=false. ALLOW_SEND=false. Claimable stays 0.2782.
