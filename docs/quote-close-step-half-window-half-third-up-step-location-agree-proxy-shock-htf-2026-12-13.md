# quote-close-step-half-window-half-third-up-step-location-agree-proxy-shock-htf — Track 2 Q2JA

整理時間：2026-12-13 03:44（香港時間 UTC+8）  
Branch：`cursor/q2ja-quote-close-step-half-window-half-third-up-step-location-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen did not run and is not the seal. Geometry is not a daily rate. Local desk seal ZERO_FAMILY_EXHAUSTED 0/24.  
Do not merge.

## 上游
- #1240 QCSHWHSDSLA：local seal accepted. Seal `e27c6e754cf88e8ee0653fad630a786097fd6e6f`. Accepted head `c0a1912ebc2095a308f1372f0b6c80e7c470931b`.
- This tip merge-base equals that accepted head.
- #1240 stays accepted. Do not reseal #1240. Do not merge #1240.
- #1241 mid-to-mean local seal stays accepted. Do not reseal #1241. Do not merge #1241. #1241 is not an ancestor of this tip.
- #1239 change mid-to-mean local seal stays accepted. Do not reseal #1239. Do not merge #1239. #1239 is not an ancestor of this tip.
- #1238, #1237, #1236, #1235, #1234, #1233, #1232, #1231, #1229, and #1228 stay accepted.
- #1223 fourth-smallest-step location stays held. This tip is not built on held #1223 and is not stacked on #1223.
- #1219 last minimum-step location stays held. This tip is not built on held #1219 and is not stacked on #1219.
- Last up-step location, first and last down-step location, first and last zero-step, zero-step span, sign-change span, and down-count stay held.

## 機制
- Live series：inside WIN=24, take the 24 closes. Split them into the first 12 and the last 12. Each half has 11 signed close steps. Drop exact-zero steps on each half. The third up-step location is the index, among those remaining steps, of the third strictly positive step. A half with fewer than three remaining positive steps has location -1.
- The live series is 1 when the two locations are equal, and 0 otherwise.
- Windows need fully finite closes. Scoring starts after WIN+2. LOOK_H1=24. LOOK_H4=12.
- This is not sealed #1240 second down-step location, not sealed #1238 second up-step location, not sealed #1232 first up-step location, not held last up-step location, not sealed #1236 down-step span, and not sealed #1234 up-step span.

## Gates
- Identity scores `(1, 1, 0, 1, 1, 1, 0, 1, 1, 1)`. Identity-vector match alone is not a hold. Period-6 windows printed 5/5; standing windows printed 4/4. Both pairs agreed, so the score matched.
- The handed live series matches the written definition, maxdiff 0, on the geometry path and on EURUSD and XAUUSD H1. KEPT_PEER_1240 0.0. KEPT_PEER_1238 0.0.
- Geometry assert passed. Geometry reprint early 0.75, late 0.25, std 0.4971510475815348, n=394. Late stayed below 0.35. H4 look=12 formed 302 finite z values and 372 finite levels on the geometry path.
- One named path survived every non-maxdiff gate. Geometry clock is white period-6 amp 0.010 seed 3: nearest mean abs `0.20050761421319796` versus held down-count, complement `0.799492385786802`, Spearman `0.5985573328969642`, desk inversion `0.055489`.
- Desk live H1 maxdiff rematched the accepted measurement. EURUSD finite 8318, ones 1124, zeros 7194. XAUUSD finite 8315, ones 1146, zeros 7169. Versus sealed #1240 raw maxdiff 1, EURUSD disagree 1902, XAUUSD disagree 1875. Versus sealed #1238 disagree 1642 and 1677. Versus sealed #1236 disagree 2201 and 2192. Smallest finite overlap maxdiff 0.359375, XAUUSD rolling level versus sealed #1238 second up-step location, disagree 8209 of 8269. HOLD false.
- Wave32 M5 caches were used. Public bars were not downloaded. Force fetch false.

## Screen
Cloud screen did not run and is not the seal. The handoff import failure is not a hold. Local desk seal ran on the handed head.

Local prescreen EURUSD+XAUUSD H1, n_is≥50 and e_is>0. Two cells cleared that cell gate, so the full 24 ran. The IS-stable gate still failed those cells. Pass 0/24.

- EURUSD Fail n_is=156 e_is=+0.03470678773536876 e_oos=−0.11153632034013473
- EURUSD Clear n_is=71 e_is=−0.12329261421271694 e_oos=−0.1375149942358534
- EURUSD Both n_is=166 e_is=+0.03311702322927222 e_oos=−0.14339312432234927
- XAUUSD Fail n_is=163 e_is=−0.08452148777150938 e_oos=−0.14734164005488556
- XAUUSD Clear n_is=66 e_is=−0.010541234415016702 e_oos=−0.05035950399644094
- XAUUSD Both n_is=167 e_is=−0.0963603972739687 e_oos=−0.17145222831575693

Best scanned nonpass proxy is 0.00018038431069599726, about 0.0180%/day, on `XAGUSD-QCSHWHTUSLAHTF-H4-QcshwhtuslaFail-L12-M1-R18-TS18`, n_is=136, e_is=−0.36885117156255925, e_oos=+0.052348817849817667, not admitted. Any admit below 0.611%/day is rejected. No cell cleared 0.611%/day. Status `THICK_EDGE_QCSHWHTUSLAHTF_ZERO_FAMILY_EXHAUSTED` 0/24.

The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160.

Local seal commit `c69b5f0c7d3f393392fef76be0af6d4a47093eea`. The following commit records this SHA. The seal commit is not moved.

Runner next family, not opened：`next-class-chosen-at-seal`. This tip does not name the next class. No second class.

Do not merge. Cloud screen did not run. First-to-mean stays closed. Mid-to-mean stays closed. ENABLE=false. ALLOW_SEND=false. Claimable stays 0.2782.
