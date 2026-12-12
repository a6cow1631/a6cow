# quote-close-step-half-window-half-up-step-span-agree-proxy-shock-htf — Track 2 Q2IW

整理時間：2026-12-13 02:12（香港時間 UTC+8）  
Branch：`cursor/q2iw-quote-close-step-half-window-half-up-step-span-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local desk seal ZERO_FAMILY_EXHAUSTED 0/24.  
Do not merge.

## 上游
- #1232 QCSHWHFUSLA：local seal accepted. Seal `a41e8a50d16ea5e3f10e1af264a489f0147fcfe9`. Accepted head `90187328de7c32018c72ec57ff46f9c89cc36510`.
- This tip merge-base equals that accepted head.
- #1232 stays accepted. Do not reseal #1232. Do not merge #1232.
- #1233 first-to-mean local seal stays accepted. Do not reseal #1233. Do not merge #1233. #1233 is not an ancestor of this tip.
- #1231 last-to-mean local seal stays accepted. Do not reseal #1231.
- #1229 and #1228 stay accepted.
- #1223 fourth-smallest-step location stays held. This tip is not built on held #1223 and is not stacked on #1223.
- #1219 last minimum-step location stays held. This tip is not built on held #1219 and is not stacked on #1219.
- Last up-step location, first and last down-step, first and last zero-step, zero-step span, and sign-change span stay held.
- Down-step span was not opened.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half has 11 signed close steps. Drop exact-zero steps on each half. An up-step is a remaining step greater than zero. The first up-step location is the index, among those remaining steps, of the first up-step. The last up-step location is the index of the last up-step. The up-step span is the last location minus the first location. A half with no remaining up-step has span -1. A half with one up-step has span 0.
- The live series is 1 when the two spans are equal, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2. LOOK_H1=24. LOOK_H4=12.
- This is not sealed #1232 first up-step location agreement, not held last up-step location agreement, not a sign-change location, not held sign-change span, not sealed #1229 half up-count agreement, not sealed #1169, not sealed #1227 half sign-change count agreement, not sealed #1166, not sealed fifth-smallest-step location agreement, not held fourth-smallest-step location agreement, not sealed third-smallest-step location agreement, not sealed second-smallest-step location agreement, not sealed smallest-step location agreement, not held last minimum-step location agreement, not median-step location, not a run length, and not a sign-run.

## Gates
- Identity scores `(1, 1, 0, 1, 1, 1, 0, 1, 1, 1)`. Identity-vector match alone is not a hold. Period-6 spans printed 7/7; standing spans printed 4/4. Both pairs agreed, so the score matched.
- The handed live series matches the written definition, maxdiff 0, on the geometry path and on EURUSD and XAUUSD H1.
- Geometry assert passed. Geometry reprint early 0.85, late 0.25, std 0.4995875543855102, n=394. Late stayed below 0.35. H4 look=12 formed 308 finite z values and 372 finite levels on the geometry path.
- Two named paths survived every non-maxdiff gate. Widest survivor is white period-6 amp 0.010 seed 17: nearest mean abs `0.20304568527918782` versus held last up-step location, complement `0.7969543147208122`, Spearman `0.598801254383486`, desk inversion `0.056406`. Other survivor is white period-6 amp 0.010 seed 3: nearest mean abs `0.20050761421319796`, desk inversion `0.061132`.
- Desk live H1 maxdiff rematched the accepted measurement. EURUSD finite 8318, ones 1444, zeros 6874. XAUUSD finite 8315, ones 1650, zeros 6665. Versus sealed #1232 raw maxdiff 1, EURUSD disagree 2513, XAUUSD disagree 2456. Smallest finite overlap maxdiff 0.3958333333333333, XAUUSD rolling level versus held sign-change span. HOLD false.
- Wave32 M5 caches were used. Public bars were not downloaded. Force fetch false.

## Screen
Cloud screen did not run and is not the seal. The handoff import failure is not a hold. Local desk seal ran on the handed head.

Local prescreen EURUSD+XAUUSD H1, n_is≥50 and e_is>0. XAUUSD Fail cleared that cell gate with n_is=108 and e_is=+0.006483607011219372, so the full 24 ran. The IS-stable gate still failed that cell: e_is_knife<0.03 and IS≪OOS. Pass 0/24.

- EURUSD Fail n_is=105 e_is=−0.335549635941376 e_oos=−0.23014091605696996
- EURUSD Clear n_is=47 e_is=−0.25891248015003276 e_oos=−0.6406962025316489
- EURUSD Both n_is=107 e_is=−0.37920524323475735 e_oos=−0.1982925942714772
- XAUUSD Fail n_is=108 e_is=+0.006483607011219372 e_oos=+0.16782454192371477
- XAUUSD Clear n_is=37 e_is=−0.0521089452700514 e_oos=−0.011833912411266126
- XAUUSD Both n_is=110 e_is=−0.05549325654568781 e_oos=+0.274967399066572

Best scanned nonpass proxy is 0.001072797658205315, about 0.1073%/day, on `EURUSD-QCSHWHUSSAHTF-H4-QcshwhussaFail-L12-M1-R18-TS18`, not admitted. Any admit below 0.611%/day is rejected. No cell cleared 0.611%/day. Status `THICK_EDGE_QCSHWHUSSAHTF_ZERO_FAMILY_EXHAUSTED` 0/24.

Local seal commit `bd637269769c5bb401f6eaac7692c88ceb1e0d86`. The following commit records this SHA. The seal commit is not moved.

Runner next family, not opened：`next-class-chosen-at-seal`. This tip does not name the next class. No second class.

Do not merge. Cloud screen did not run. The queued change last-to-mean maxdiff was not started. ENABLE=false. ALLOW_SEND=false. Claimable stays 0.2782.
