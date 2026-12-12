# Broker quoted-spread change last-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-change-last-to-mean-htf`

## Frozen definition

Inside the look window, the change series is the absolute first difference of the resampled broker spread. The level is the last absolute change in that window minus the mean of the finite absolute changes in the same window. The level stays in broker-spread points. A window is dropped when either of the last two spreads is not finite, or when fewer than 4 finite absolute changes remain. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqscltm_z|>=1.50` and `level>=BQSCLTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `-3.4782608695652173`. Modes are `BqscltmFail`, `BqscltmClear`, `BqscltmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | -3.4782608695652173 | 16.937593019269404 | 1.652173913043478 | 0.3176244289492666 |
| XAUUSD | 8308 | 0.0 | 33.0458136695375 | 2.608695652173913 | 0.5451372171401059 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **31.859465251348134**, not 0. That overlap is EURUSD rolling level versus sealed half-window min ratio.

This cloud screen is not the seal. Desk will seal locally.

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_change_last_to_mean_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 0/6. Escalate full 24: false.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 221 | -0.2589 | -0.1735 | -0.001169 |
| EURUSD H1 Clear | 24 | -0.4810 | -0.3700 | -0.000317 |
| EURUSD H1 Both | 221 | -0.2589 | -0.1735 | -0.001169 |
| XAUUSD H1 Fail | 78 | -0.1214 | 0.1522 | 0.000534 |
| XAUUSD H1 Clear | 5 | -0.0818 | -1.0495 | -0.000123 |
| XAUUSD H1 Both | 79 | -0.1096 | 0.1522 | 0.000534 |

Status `THICK_EDGE_BQSCLTMHTF_PRESCREEN_FAIL`. Best positive OOS proxy `0.0005340710727954289` on `XAUUSD-BQSCLTMHTF-H1-BqscltmFail-L24-M2-R48-TS48`, not admitted. Near 0.61%/day: false.

Cloud screen SHA: `e28e0d98e2e6e12ac4acce03a0bc22af0ac78a15`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_change_last_to_mean_htf_2026_12_12/`

## Stack

Opened from accepted #1233 head `32fec42dbc5bf98734058e06556090dcdbceb622`. Git base `cursor/broker-quoted-spread-first-to-mean-htf-3a4a`. Not stacked on held #1223 or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal
