# Broker quoted-spread quarter-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-quarter-to-mean-htf`

## Frozen definition

Inside the look window, the level is the first-quarter resampled broker spread of that window minus the mean of the finite spreads in that same window. The quarter index is `window.size // 4`. The level stays in broker-spread points. A window is dropped when the quarter spread is not finite, or when fewer than 4 finite spreads remain. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqsqtm_z|>=1.50` and `level>=BQSQTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `-1.75`. Modes are `BqsqtmFail`, `BqsqtmClear`, `BqsqtmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | -1.75 | 12.706841566215791 | 0.875 | 0.02236114450589084 |
| XAUUSD | 8308 | 0.0 | 28.390171594844745 | 1.6666666666666572 | 0.5456186807896004 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **19.290798611111114**, not 0. That overlap is EURUSD rolling level versus sealed #1241 mid-to-mean.

This cloud screen is not the seal. Local desk seal follows.

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_quarter_to_mean_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 0/6. Escalate full 24: false.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 6 | -0.3077 | 0.0000 | 0.000000 |
| EURUSD H1 Clear | 3 | -0.1600 | 0.0000 | 0.000000 |
| EURUSD H1 Both | 6 | -0.3077 | 0.0000 | 0.000000 |
| XAUUSD H1 Fail | 24 | -0.1061 | 0.0208 | 0.000045 |
| XAUUSD H1 Clear | 4 | -1.0495 | -0.0287 | -0.000017 |
| XAUUSD H1 Both | 24 | -0.1061 | 0.1018 | 0.000220 |

Status `THICK_EDGE_BQSQTMHTF_PRESCREEN_FAIL`. Best positive OOS proxy `0.0002203041083240004` on `XAUUSD-BQSQTMHTF-H1-BqsqtmBoth-L24-M2-R48-TS48`, not admitted. Near 0.61%/day: false.

Cloud screen SHA: `b431da335053af473b9882e27ed643ce34902723`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_quarter_to_mean_htf_2026_12_12/`

## Stack

Opened from accepted #1241 head `be59cbe65af4e27fb558ab0569af1d3319a2f24b`. Git base `cursor/broker-quoted-spread-mid-to-mean-htf-3a4a`. Not stacked on #1242, held #1223, or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal
