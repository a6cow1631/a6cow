# Broker quoted-spread threequarter-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-threequarter-to-mean-htf`

## Frozen definition

Inside the look window, the level is the third-quarter resampled broker spread of that window minus the mean of the finite spreads in that same window. The third-quarter index is `(3 * window.size) // 4`. The level stays in broker-spread points. A window is dropped when the third-quarter spread is not finite, or when fewer than 4 finite spreads remain. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqstqtm_z|>=1.50` and `level>=BQSTQTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `-1.75`. Modes are `BqstqtmFail`, `BqstqtmClear`, `BqstqtmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | -1.75 | 12.753274231944028 | 0.875 | 0.02224092329886992 |
| XAUUSD | 8308 | 0.0 | 28.503992916773466 | 1.6666666666666572 | 0.545739046701974 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **15.432870370370374**, not 0. That overlap is EURUSD rolling level versus sealed #1243 quarter-to-mean.

This cloud screen is not the seal. Local desk seal follows.

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_threequarter_to_mean_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 0/6. Escalate full 24: false.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 6 | -0.6600 | 1.8400 | 0.000113 |
| EURUSD H1 Clear | 2 | 1.8400 | 1.8400 | 0.000113 |
| EURUSD H1 Both | 6 | -0.1600 | 1.8400 | 0.000113 |
| XAUUSD H1 Fail | 28 | -0.0409 | -0.0677 | -0.000115 |
| XAUUSD H1 Clear | 6 | 0.4505 | 0.0478 | 0.000025 |
| XAUUSD H1 Both | 28 | -0.0409 | -0.2004 | -0.000352 |

Status `THICK_EDGE_BQSTQTMHTF_PRESCREEN_FAIL`. Best positive OOS proxy `0.00011270097830710532` on `EURUSD-BQSTQTMHTF-H1-BqstqtmFail-L24-M2-R48-TS48`, not admitted. Near 0.61%/day: false.

Cloud screen SHA: `baec85b44d0f5825b78cbcc19507622f31ff89ea`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_threequarter_to_mean_htf_2026_12_12/`

## Stack

Opened from accepted #1243 head `d29ba4fc91655e18ae73867c1f76c88c758dd2b3`. Git base `cursor/broker-quoted-spread-quarter-to-mean-htf-3a4a`. Not stacked on #1242, held #1223, or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal
