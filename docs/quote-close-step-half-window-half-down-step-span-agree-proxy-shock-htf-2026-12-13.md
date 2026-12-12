# quote-close-step-half-window-half-down-step-span-agree-proxy-shock-htf — Track 2 Q2IX

整理時間：2026-12-13 02:38（香港時間 UTC+8）  
Branch：`cursor/q2ix-quote-close-step-half-window-half-down-step-span-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local desk seal ZERO_FAMILY_EXHAUSTED 0/24.  
Do not merge.

## 上游
- #1234 QCSHWHUSSA：local seal accepted. Seal `bd637269769c5bb401f6eaac7692c88ceb1e0d86`. Accepted head `2d9586f1d7fbf75926bc540f74f356e2a85458f3`.
- This tip merge-base equals that accepted head.
- #1234 stays accepted. Do not reseal #1234. Do not merge #1234.
- #1235 change last-to-mean local seal stays accepted. Do not reseal #1235. Do not merge #1235. #1235 is not an ancestor of this tip.
- #1233 first-to-mean local seal stays accepted. Do not reseal #1233. Do not open that class.
- #1232, #1231, #1229, and #1228 stay accepted.
- #1223 fourth-smallest-step location stays held. This tip is not built on held #1223 and is not stacked on #1223.
- #1219 last minimum-step location stays held. This tip is not built on held #1219 and is not stacked on #1219.
- First and last down-step location, first and last zero-step, zero-step span, sign-change span, and down-count stay held.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half has 11 signed close steps. Drop exact-zero steps on each half. A down-step is a remaining step less than zero. The first down-step location is the index, among those remaining steps, of the first down-step. The last down-step location is the index of the last down-step. The down-step span is the last location minus the first location. A half with no remaining down-step has span -1. A half with one down-step has span 0.
- The live series is 1 when the two spans are equal, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2. LOOK_H1=24. LOOK_H4=12.
- This is not sealed #1234 up-step span agreement, not held first or last down-step location agreement, not sealed #1232 first up-step location, not held last up-step, not held first or last zero-step, not held zero-step span, not held sign-change span, not sealed half up-count #1229, not held down-count, not sealed half sign-change count #1227, not sealed #1166, and not sealed #1226.

## Gates
- Identity scores `(1, 1, 0, 1, 1, 1, 0, 1, 1, 1)`. Identity-vector match alone is not a hold. Period-6 spans printed 8/8; standing spans printed 5/5. Both pairs agreed, so the score matched.
- The handed live series matches the written definition, maxdiff 0, on the geometry path and on EURUSD and XAUUSD H1.
- Geometry assert passed. Geometry reprint early 0.725, late 0.20833333333333334, std 0.49562620995913237, n=394. Late stayed below 0.35. H4 look=12 formed 312 finite z values and 372 finite levels on the geometry path.
- One named path survived every non-maxdiff gate. Survivor is white period-6 amp 0.010 seed 3: nearest mean abs `0.20812182741116753` versus sealed #1234 up-step span, complement `0.7918781725888324`, Spearman `0.580010263943359`, desk inversion `0.067366`.
- Desk live H1 maxdiff rematched the accepted measurement. EURUSD finite 8318, ones 1579, zeros 6739. XAUUSD finite 8315, ones 1540, zeros 6775. Versus sealed #1234 raw maxdiff 1, EURUSD disagree 2181, XAUUSD disagree 2234. Smallest finite overlap maxdiff 0.3802083333333334, EURUSD rolling level versus half-window second-step magnitude agreement. HOLD false.
- Wave32 M5 caches were used. Public bars were not downloaded. Force fetch false.

## Screen
Cloud screen did not run and is not the seal. The handoff import failure is not a hold. Local desk seal ran on the handed head.

Local prescreen EURUSD+XAUUSD H1, n_is≥50 and e_is>0. Three cells cleared that cell gate, so the full 24 ran. The IS-stable gate still failed those cells. Pass 0/24.

- EURUSD Fail n_is=123 e_is=+0.1422916777889061 e_oos=−0.15796500171098718
- EURUSD Clear n_is=50 e_is=−0.33858318760513006 e_oos=−0.9952061929223897
- EURUSD Both n_is=125 e_is=+0.013153890559115916 e_oos=−0.21456877529589416
- XAUUSD Fail n_is=129 e_is=−0.12533095894768465 e_oos=+0.20703689416050697
- XAUUSD Clear n_is=58 e_is=+0.058408895413493006 e_oos=−0.14766481133988443
- XAUUSD Both n_is=131 e_is=−0.018572070469973674 e_oos=+0.18799775538781394

Best scanned nonpass proxy is 0.0007868545271001889, about 0.0787%/day, on `XAUUSD-QCSHWHDSSAHTF-H1-QcshwhdssaFail-L24-M2-R48-TS48`, n_is=129, e_is=−0.12533095894768465, e_oos=+0.20703689416050697, not admitted. Any admit below 0.611%/day is rejected. No cell cleared 0.611%/day. Status `THICK_EDGE_QCSHWHDSSAHTF_ZERO_FAMILY_EXHAUSTED` 0/24.

Local seal commit `7f9aafdab42c9c73ba974d4f7ff0c18c04896399`. The following commit records this SHA. The seal commit is not moved.

Runner next family, not opened：`next-class-chosen-at-seal`. This tip does not name the next class. No second class.

Do not merge. Cloud screen did not run. First-to-mean stays closed. ENABLE=false. ALLOW_SEND=false. Claimable stays 0.2782.
