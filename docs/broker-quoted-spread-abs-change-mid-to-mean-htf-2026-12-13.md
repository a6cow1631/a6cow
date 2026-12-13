# Broker quoted-spread abs-change-mid-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal. This handoff does not run the cloud screen.

Family: `broker-quoted-spread-abs-change-mid-to-mean-htf`

## Frozen definition

Inside the look window, absolute broker-spread changes are formed. The middle absolute change is the absolute change at index `diffs.size // 2`, matching sealed change mid-to-mean. The level is the absolute gap from that middle absolute change to the mean of the finite absolute changes in the same window. A window is dropped when the middle absolute change is not finite, or when fewer than 4 finite absolute changes remain. The level stays in broker-spread points. LOOK_H1=24. LOOK_H4=12.

Sealed change mid-to-mean keeps the sign of middle absolute change minus that mean. This class keeps the absolute gap. Sealed abs-change-first-to-mean uses the first absolute change. Sealed abs-change-last-to-mean uses the last absolute change. Sealed mean-abs-change is the window mean of absolute changes. Sealed abs-mid-to-mean is the absolute gap from the mid spread level to the window mean of the spreads.

The strategy arm is `|bqsacmtm_z|>=1.50` and `level>=BQSACMTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `3.8260869565217392`. Modes are `BqsacmtmFail`, `BqsacmtmClear`, `BqsacmtmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | 3.8260869565217392 | 14.376859395087942 | 2.260869565217391 | 0.03233950468862708 |
| XAUUSD | 8308 | 0.0 | 31.366547303729188 | 6.956521739130435 | 0.5451372171401059 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. Screen H1 bars EURUSD 8344, XAUUSD 8341. Screen EURUSD std 14.377686565690567, XAUUSD std 55.20500454420038. Those screen identity stds are screen-resample figures and are not a choice rematch. H4 look=12 stayed 2148 and 2243. H4 rebuild maxdiff 0. Neighbor wait-note nearest compared mean abs: EURUSD 3.675062985458461 sealed mean-abs-change, XAUUSD 3.4297377069770363 sealed mean-abs-change. Screen nearest EURUSD 3.6821227006688964, XAUUSD 4.028166510708815, both sealed mean-abs-change.

## Worker live H1 maxdiff

Worker live H1 maxdiff is a measurement only, not a desk figure and not a seal. HOLD false. Smallest finite overlap maxdiff **8.589749396135264**, not 0. That overlap is wait-note and screen EURUSD rolling level versus sealed change first-to-mean. Worker raw reprint 34.869565217391305 is the wait-note and screen EURUSD raw overlap versus sealed change mid-to-mean, not the smallest finite overlap. Highest |Spearman| 0.9903145234977397 is the screen-resample XAUUSD rolling level versus sealed abs-mid-to-mean and stays below 0.995. Wait-note highest |Spearman| 0.9901135581490269. Highest raw |Spearman| 0.9881678936666252. Lowest defined inversion 0.020374898125509373, usable 13497. Highest defined inversion 0.9521048651373835. Standing inversion on the highest rolling-level pair rematched 0.0338452273411623, usable 16605. Inversion stayed inside 0.01 and 0.99. USABLE_1_OR_2 0.

Named raw maxdiffs rematched the accepted full measure on the wait-note resample: sealed abs-change-first-to-mean 168.0 / 1320.2608695652175, sealed abs-change-last-to-mean 168.0 / 1320.2608695652175, sealed mean-abs-change 158.43478260869563 / 1194.521739130435, sealed abs-first-to-mean 168.33333333333334 / 1322.8804347826087, sealed change mid-to-mean 34.869565217391305 / 251.47826086956522, sealed window range 190.04347826086956 / 1383.1304347826087.

Worker note: `internal/broker-quoted-spread-abs-change-mid-to-mean-live-maxdiff-2026-12-13.md`.

This handoff does not run the cloud screen. Cloud clear is not the seal. Do not ask the desk. Do not start a desk job.

## Stack

Opened from accepted #1257 record head `e584d43a8e9921ef8d397ab81bfa354edaaa5715`. Git base `cursor/broker-quoted-spread-abs-change-first-to-mean-htf-3a4a`. Stacked on #1257. Not stacked on held #1246, held #1223, or held #1219. Abs-change-quarter-to-mean and abs-change-threequarter-to-mean stay unchosen.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal
- Do not screen in this handoff
