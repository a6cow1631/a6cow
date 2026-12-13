# Broker quoted-spread abs-change-threequarter-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal. This handoff does not run the cloud screen.

Family: `broker-quoted-spread-abs-change-threequarter-to-mean-htf`

## Frozen definition

Inside the look window, absolute broker-spread changes are formed. The third-quarter absolute change is the absolute change at index `(3 * diffs.size) // 4`, matching held change-threequarter-to-mean. The level is the absolute gap from that third-quarter absolute change to the mean of the finite absolute changes in the same window. A window is dropped when the third-quarter absolute change is not finite, or when fewer than 4 finite absolute changes remain. The level stays in broker-spread points. LOOK_H1=24. LOOK_H4=12.

Held change-threequarter-to-mean keeps the sign of third-quarter absolute change minus that mean. This class keeps the absolute gap. Sealed abs-change-quarter-to-mean uses the first-quarter absolute change. Sealed abs-change-mid-to-mean uses the middle absolute change. Sealed abs-change-first-to-mean uses the first absolute change. Sealed abs-change-last-to-mean uses the last absolute change. Sealed mean-abs-change is the window mean of absolute changes. Sealed abs-threequarter-to-mean is the absolute gap from the third-quarter spread level to the window mean of the spreads.

The strategy arm is `|bqsac3qtm_z|>=1.50` and `level>=BQSAC3QTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `3.8260869565217392`. Modes are `Bqsac3qtmFail`, `Bqsac3qtmClear`, `Bqsac3qtmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | 3.8260869565217392 | 14.389255388049886 | 2.260869565217391 | 0.03221928348160615 |
| XAUUSD | 8308 | 0.0 | 31.321345688049643 | 6.956521739130435 | 0.5451372171401059 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. Screen H1 bars EURUSD 8344, XAUUSD 8341. Screen EURUSD std 14.3900657153324, XAUUSD std 55.181330592676076. Those screen identity stds are screen-resample figures and rematched the accepted full measure. Screen EURUSD IQR 2.260869565217391, near-median 0.03221153846153846. Screen XAUUSD IQR 6.956521739130435, near-median 0.5452687267043405. H4 look=12 stayed 2148 and 2243. H4 rebuild maxdiff 0. Neighbor wait-note nearest compared mean abs: EURUSD 3.6869701119625327 sealed mean-abs-change, XAUUSD 3.386165246697787 sealed mean-abs-change. Screen nearest EURUSD 3.6940269648829434, XAUUSD 3.9854776230977937, both sealed mean-abs-change.

## Accepted worker live H1 maxdiff

Worker live H1 maxdiff is accepted. HOLD false. Smallest finite overlap maxdiff **10.654589371980675**, not 0. That overlap is wait-note and screen EURUSD rolling level versus held change-threequarter-to-mean. Raw reprint 34.869565217391305 is the wait-note and screen EURUSD raw overlap versus held change-threequarter-to-mean, not the smallest finite overlap. Highest |Spearman| 0.9926144407099392 is the screen-resample XAUUSD rolling level versus sealed abs-change-mid-to-mean and stays below 0.995. Highest raw |Spearman| 0.9881954535678575. Prior recheck 0.9918500796544941. Lowest defined inversion 0.020969176052163602, usable 13496. Lowest defined rolling-level inversion 0.026020961329960245, usable 16602. Highest defined inversion 0.9531460296096904, usable 11888. Worker standing inversion stays comparison only. Both stay inside 0.01 and 0.99. USABLE_1_OR_2 0.

Named raw maxdiffs rematched the accepted full measure on the wait-note resample: sealed abs-change-quarter-to-mean 161.91304347826087 / 1194.521739130435, sealed abs-change-mid-to-mean 158.43478260869563 / 1194.521739130435, sealed abs-change-first-to-mean 168.0 / 1320.2608695652175, sealed abs-change-last-to-mean 168.0 / 1320.2608695652175, sealed abs-threequarter-to-mean 160.33333333333334 / 1260.0108695652175, sealed mean-abs-change 157.91304347826087 / 1194.521739130435, sealed abs-first-to-mean 168.33333333333334 / 1322.8804347826087, held change-threequarter-to-mean 34.869565217391305 / 251.47826086956522, sealed window range 191.7826086956522 / 1383.1304347826087.

Worker note: `internal/broker-quoted-spread-abs-change-threequarter-to-mean-live-maxdiff-2026-12-13.md`. Full-measure note: `internal/broker-quoted-spread-abs-change-threequarter-to-mean-full-measure-2026-12-13.md`.

This handoff does not run the cloud screen. Cloud clear is not the seal. Do not ask the desk. Do not start a desk job.

## Stack

Opened from accepted #1259 record head `9965c00748c8b757a26cc948764d96f6292c91a9`. Git base `cursor/broker-quoted-spread-abs-change-quarter-to-mean-htf-3a4a`. Not stacked on held #1246, held #1223, or held #1219. This class branch handoff does not open a PR.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal
- Do not screen in this handoff
