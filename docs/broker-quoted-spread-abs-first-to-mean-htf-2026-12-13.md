# Broker quoted-spread abs-first-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-abs-first-to-mean-htf`

## Frozen definition

Inside the look window, the level is the absolute difference between the first resampled broker spread and the mean of the finite spreads in that same window. The first spread is the spread at the first bar of the look window. The level stays in broker-spread points. A window is dropped when that first spread is not finite, or when fewer than 4 finite spreads remain. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqsaftm_z|>=1.50` and `level>=BQSAFTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `1.833333333333334`. Modes are `BqsaftmFail`, `BqsaftmClear`, `BqsaftmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | 1.833333333333334 | 12.347715851336213 | 1.083333333333334 | 0.03594614089925463 |
| XAUUSD | 8308 | 0.0 | 28.51739784717145 | 3.3333333333333144 | 0.5454983148772268 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243. Neighbor wait-note nearest compared mean abs: EURUSD 3.493398783398229 tick-volume MAD ratio, XAUUSD 4.800302920879474 held abs-last-to-mean.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **21.492042824074073**, not 0. That overlap is EURUSD rolling level versus held abs-last-to-mean. Nearest |Spearman| 0.9912760705725899. Inversion range 0.025676664228237014 to 0.9356787201044813, inside 0.01 and 0.99.

Desk note: `internal/broker-quoted-spread-abs-first-to-mean-live-maxdiff-2026-12-13.md`.

This cloud screen is not the seal. Local desk seal follows.

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_abs_first_to_mean_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 0/6. Escalate full 24: false.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 11 | -0.4224 | 1.2825 | 0.000157 |
| EURUSD H1 Clear | 2 | -0.1991 | -0.8696 | -0.000107 |
| EURUSD H1 Both | 11 | -0.4224 | 0.6304 | 0.000077 |
| XAUUSD H1 Fail | 56 | -0.0707 | -0.0325 | -0.000049 |
| XAUUSD H1 Clear | 12 | 0.0548 | 0.4697 | 0.000220 |
| XAUUSD H1 Both | 57 | -0.1712 | -0.0325 | -0.000049 |

Status `THICK_EDGE_BQSAFTMHTF_PRESCREEN_FAIL`. Best positive OOS proxy `0.00021970867991894796` on `XAUUSD-BQSAFTMHTF-H1-BqsaftmClear-L24-M2-R48-TS48`, not admitted. Near 0.61%/day: false.

Cloud screen SHA: `6fa3e1a7c86a98c899d7ff6b9c4ee3fbb40f81f4`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_abs_first_to_mean_htf_2026_12_12/`

## Stack

Opened from accepted #1250 head `6a74f49059b23ab41dfe926389edb9bb0b4ae31d`. Git base `cursor/broker-quoted-spread-last-to-max-htf-3a4a`. Not stacked on held #1246, held #1223, or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal
