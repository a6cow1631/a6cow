# Broker quoted-spread abs-change-quarter-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal. This handoff does not run the cloud screen.

Family: `broker-quoted-spread-abs-change-quarter-to-mean-htf`

## Frozen definition

Inside the look window, absolute broker-spread changes are formed. The first-quarter absolute change is the absolute change at index `diffs.size // 4`, matching sealed change quarter-to-mean. The level is the absolute gap from that first-quarter absolute change to the mean of the finite absolute changes in the same window. A window is dropped when the first-quarter absolute change is not finite, or when fewer than 4 finite absolute changes remain. The level stays in broker-spread points. LOOK_H1=24. LOOK_H4=12.

Sealed change quarter-to-mean keeps the sign of first-quarter absolute change minus that mean. This class keeps the absolute gap. Sealed abs-change-mid-to-mean uses the middle absolute change. Sealed abs-change-first-to-mean uses the first absolute change. Sealed abs-change-last-to-mean uses the last absolute change. Sealed mean-abs-change is the window mean of absolute changes. Sealed abs-quarter-to-mean is the absolute gap from the first-quarter spread level to the window mean of the spreads.

The strategy arm is `|bqsacqtm_z|>=1.50` and `level>=BQSACQTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `3.8260869565217392`. Modes are `BqsacqtmFail`, `BqsacqtmClear`, `BqsacqtmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | 3.8260869565217392 | 14.412889634876178 | 2.260869565217391 | 0.032099062274585234 |
| XAUUSD | 8308 | 0.0 | 31.330375587250593 | 6.956521739130435 | 0.5451372171401059 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. Screen H1 bars EURUSD 8344, XAUUSD 8341. Screen EURUSD std 14.413683889416058, XAUUSD std 55.1873958997279. Those screen identity stds are screen-resample figures and rematched the choice-time screen identity. Screen EURUSD IQR 2.260869565217391, near-median 0.03209134615384615. Screen XAUUSD IQR 6.956521739130435, near-median 0.5452687267043405. H4 look=12 stayed 2148 and 2243. H4 rebuild maxdiff 0. Neighbor wait-note nearest compared mean abs: EURUSD 3.690629018263169 sealed mean-abs-change, XAUUSD 3.4075485126959864 sealed mean-abs-change. Screen nearest EURUSD 3.697684991638796, XAUUSD 4.009012447004825, both sealed mean-abs-change.

## Accepted desk live H1 maxdiff

Desk live H1 maxdiff is accepted. HOLD false. Smallest finite overlap maxdiff **8.58197463768116**, not 0. That overlap is wait-note and screen EURUSD rolling level versus sealed change first-to-mean. Raw reprint 34.869565217391305 is the wait-note and screen EURUSD raw overlap versus sealed change quarter-to-mean, not the smallest finite overlap. Highest |Spearman| 0.9928850423464259 is the screen-resample XAUUSD rolling level versus sealed abs-change-mid-to-mean and stays below 0.995. Wait-note highest |Spearman| 0.992875014573949. Highest raw |Spearman| 0.9880946288561021. Prior recheck 0.9928110705920141. Lowest defined inversion 0.01908001774885372, usable 13522. Screen-resample lowest defined inversion 0.020077048451622462, usable 13498. Highest defined inversion 0.9537737434863002, usable 11898. Desk inversion on the highest rolling-level pair is the live figure: 0.0266232983977834, usable 16602. Worker standing inversion on that pair stays comparison only: 0.02662490211433046, usable 16601. Both stay inside 0.01 and 0.99. USABLE_1_OR_2 0.

Named raw maxdiffs rematched the accepted full measure on the wait-note resample: sealed abs-change-mid-to-mean 161.91304347826087 / 1194.521739130435, sealed abs-change-first-to-mean 173.39130434782606 / 1320.2608695652175, sealed abs-change-last-to-mean 168.0 / 1320.2608695652175, sealed mean-abs-change 161.91304347826087 / 1194.521739130435, sealed abs-first-to-mean 173.9873188405797 / 1322.8804347826087, sealed change quarter-to-mean 34.869565217391305 / 251.47826086956522, sealed window range 186.69565217391303 / 1383.1304347826087.

Worker note: `internal/broker-quoted-spread-abs-change-quarter-to-mean-live-maxdiff-2026-12-13.md`. Desk note: `internal/broker-quoted-spread-abs-change-quarter-to-mean-desk-live-maxdiff-2026-12-13.md`.

This handoff does not run the cloud screen. Cloud clear is not the seal. Do not ask the desk. Do not start a desk job.

## Stack

Opened from accepted #1258 record head `eb01fc4ed8c44fffb7c46b3c47f59f93a5ba64c9`. Git base `cursor/broker-quoted-spread-abs-change-mid-to-mean-htf-3a4a`. Stacked on #1258. Not stacked on held #1246, held #1223, or held #1219. Abs-change-threequarter-to-mean stays unchosen.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal
- Do not screen in this handoff
