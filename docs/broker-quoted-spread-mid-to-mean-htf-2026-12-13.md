# Broker quoted-spread mid-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-mid-to-mean-htf`

## Frozen definition

Inside the look window, the level is the middle resampled broker spread of that window minus the mean of the finite spreads in that same window. The middle index is `window.size // 2`. The level stays in broker-spread points. A window is dropped when the middle spread is not finite, or when fewer than 4 finite spreads remain. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqsmtm_z|>=1.50` and `level>=BQSMTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `-1.75`. Modes are `BqsmtmFail`, `BqsmtmClear`, `BqsmtmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | -1.75 | 12.485303293084904 | 0.875 | 0.02224092329886992 |
| XAUUSD | 8308 | 0.0 | 28.08259876227557 | 1.6666666666666572 | 0.5456186807896004 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **30.989315997383255**, not 0. That overlap is EURUSD rolling level versus sealed #1239 change mid-to-mean.

This cloud screen is not the seal. Local desk seal follows.

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_mid_to_mean_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 0/6. Escalate full 24: false.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 5 | 0.0400 | 0.0000 | 0.000000 |
| EURUSD H1 Clear | 3 | -0.1600 | 0.0000 | 0.000000 |
| EURUSD H1 Both | 5 | 0.0400 | 0.0000 | 0.000000 |
| XAUUSD H1 Fail | 23 | 0.3992 | 0.0020 | 0.000003 |
| XAUUSD H1 Clear | 4 | -1.0495 | 0.0755 | 0.000035 |
| XAUUSD H1 Both | 23 | 0.3992 | 0.0020 | 0.000003 |

Status `THICK_EDGE_BQSMTMHTF_PRESCREEN_FAIL`. Best positive OOS proxy `3.5294259748056185e-05` on `XAUUSD-BQSMTMHTF-H1-BqsmtmClear-L24-M2-R48-TS48`, not admitted. Near 0.61%/day: false.

Cloud screen SHA: `9d5dcb439e9405ba1fee671f342f1d097702df19`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_mid_to_mean_htf_2026_12_12/`

## Stack

Opened from accepted #1239 head `f0584d1be2fbf9fab88212707e49ab9f2d3ca7a6`. Git base `cursor/broker-quoted-spread-change-mid-to-mean-htf-3a4a`. Not stacked on #1240, held #1223, or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal
