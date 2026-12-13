# Broker quoted-spread abs-change-last-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-abs-change-last-to-mean-htf`

## Frozen definition

Inside the look window, the last absolute change is the absolute difference of the last two resampled spreads. The level is the absolute gap from that last absolute change to the mean of the finite absolute changes in the same window. A window is dropped when either of the last two spreads is not finite, or when fewer than 4 finite absolute changes remain. The level stays in broker-spread points. LOOK_H1=24. LOOK_H4=12.

Sealed change last-to-mean keeps the sign of last absolute change minus that mean. This class keeps the absolute gap.

The strategy arm is `|bqsacltm_z|>=1.50` and `level>=BQSACLTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `3.8260869565217392`. Modes are `BqsacltmFail`, `BqsacltmClear`, `BqsacltmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | 3.8260869565217392 | 14.725477830331629 | 2.347826086956522 | 0.034022601586919936 |
| XAUUSD | 8308 | 0.0 | 31.90123704177107 | 6.956521739130435 | 0.5451372171401059 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. Screen H1 bars EURUSD 8344, XAUUSD 8341. Screen EURUSD std 14.72630653735613, XAUUSD std 56.67590257962073. H4 look=12 stayed 2148 and 2243. Neighbor wait-note nearest compared mean abs: EURUSD 3.8801708186541495 sealed mean-abs-change, XAUUSD 3.4870004814636495 sealed mean-abs-change. Screen nearest EURUSD 3.887599289297659, XAUUSD 4.119995190573524, both sealed mean-abs-change.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **14.272192028985502**, not 0. That overlap is EURUSD rolling level versus sealed #1235 change last-to-mean. Worker reprint 34.08695652173913 is the wait-note and screen raw overlap versus that peer, not the desk figure. Highest |Spearman| 0.9901874780441794 is the screen figure and stays below 0.995. Wait-note highest |Spearman| 0.9898807080516171. Lowest defined inversion 0.019680378810298906, usable 13516. Highest defined inversion 0.9508816120906801. Desk inversion on the highest-Spearman pair is 0.036905478627332934, usable 16610. Standing inversion on that pair rematched 0.0368474923234391, usable 16609. Inversion stayed inside 0.01 and 0.99. USABLE_1_OR_2 0.

Desk note: `internal/broker-quoted-spread-abs-change-last-to-mean-live-maxdiff-2026-12-13.md`.

This cloud screen is not the seal. Do not ask the desk to seal yet.

## Stack

Opened from accepted #1255 record head `4f0bd32f468b711a6197dfc83dc17d5e01b18ae9`. Git base `cursor/broker-quoted-spread-abs-threequarter-to-mean-htf-3a4a`. Not stacked on held #1246, held #1223, or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal
