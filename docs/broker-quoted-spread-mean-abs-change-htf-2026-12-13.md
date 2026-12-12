# Broker quoted-spread mean-abs-change HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-mean-abs-change-htf`

## Frozen definition

Inside the look window, the level is the mean of the finite absolute bar-to-bar changes of the resampled broker spread. The level stays in broker-spread points. A window is dropped when fewer than 4 finite absolute changes remain. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqsmac_z|>=1.50` and `level>=BQSMAC_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `3.5652173913043477`. Modes are `BqsmacFail`, `BqsmacClear`, `BqsmacBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | 3.5652173913043477 | 2.455728136365892 | 1.7391304347826089 | 0.008415484491464294 |
| XAUUSD | 8308 | 0.0 | 11.821805410045522 | 6.956521739130435 | 0.5451372171401059 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243. Neighbor wait-note nearest compared mean abs: EURUSD 3.1141342669710252 tick-volume std ratio, XAUUSD 5.164106274378459 sealed abs-first-to-mean.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **6.092051091698322**, not 0. That overlap is EURUSD rolling level versus sealed tick-volume MAD ratio. Nearest |Spearman| 0.9945125115799582. Inversion range 0.012041805513480764 to 0.9662713432584742, inside 0.01 and 0.99.

Desk note: `internal/broker-quoted-spread-mean-abs-change-live-maxdiff-2026-12-13.md`.

This cloud screen is not the seal. Local desk seal follows.

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_mean_abs_change_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 2/6. Escalate full 24: true.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 132 | -0.1665 | 0.0315 | 0.000110 |
| EURUSD H1 Clear | 30 | -0.4601 | -0.5600 | -0.000172 |
| EURUSD H1 Both | 134 | -0.1589 | -0.0790 | -0.000290 |
| XAUUSD H1 Fail | 83 | 0.0680 | -0.3240 | -0.000398 |
| XAUUSD H1 Clear | 11 | -0.1077 | 0.4505 | 0.000053 |
| XAUUSD H1 Both | 88 | 0.1429 | -0.3240 | -0.000398 |

Status `THICK_EDGE_BQSMACHTF_ZERO_FAMILY_EXHAUSTED` 0/24. Best positive OOS proxy `0.0012078686649868795` on `GBPUSD-BQSMACHTF-H1-BqsmacBoth-L24-M2-R48-TS48`, not admitted. Near 0.61%/day: false.

Cloud screen SHA: `bc638179e07ab2c5404647626ef2952a83e5645a`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_mean_abs_change_htf_2026_12_12/`

## Stack

Opened from accepted #1251 head `5bc7024836df95f4b71eafc695d1a5f673c4b090`. Git base `cursor/broker-quoted-spread-abs-first-to-mean-htf-3a4a`. Not stacked on held #1246, held #1223, or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal
