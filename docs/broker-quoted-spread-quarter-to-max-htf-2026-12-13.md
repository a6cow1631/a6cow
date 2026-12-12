# Broker quoted-spread quarter-to-max HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-quarter-to-max-htf`

## Frozen definition

Inside the look window, the level is the first-quarter resampled broker spread minus the max of the finite spreads in that same window. The quarter index is `window.size // 4`. The level stays in broker-spread points. A window is dropped when the quarter spread is not finite, or when fewer than 4 finite spreads remain. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqsqtmx_z|>=1.50` and `level>=BQSQTMX_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `-42.0`. Modes are `BqsqtmxFail`, `BqsqtmxClear`, `BqsqtmxBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | -42.0 | 29.265780491151332 | 20.0 | 0.022120702091849003 |
| XAUUSD | 8308 | 0.0 | 106.8058399927748 | 80.0 | 0.608690418873375 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **19.711805555555557**, not 0. That overlap is EURUSD rolling level versus sealed #1248 first-to-max. Nearest |Spearman| 0.9942607335650446. Inversion range 0.015784680764949915 to 0.9800766283524904. Identity, geometry, and neighbor cleared.

Desk note: `internal/broker-quoted-spread-quarter-to-max-live-maxdiff-2026-12-13.md`.

This cloud screen is not the seal. Local desk seal follows.

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_quarter_to_max_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 0/6. Escalate full 24: false.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 83 | -0.1102 | -0.5631 | -0.001828 |
| EURUSD H1 Clear | 28 | 0.4483 | -0.3380 | -0.000331 |
| EURUSD H1 Both | 87 | -0.0395 | -0.7022 | -0.002409 |
| XAUUSD H1 Fail | 16 | -0.0668 | -0.2168 | -0.000697 |
| XAUUSD H1 Clear | 7 | -0.1924 | 0.2487 | 0.000116 |
| XAUUSD H1 Both | 17 | 0.0093 | -0.1781 | -0.000583 |

Status `THICK_EDGE_BQSQTMXHTF_PRESCREEN_FAIL`. Best positive OOS proxy `0.00011633366586837262` on `XAUUSD-BQSQTMXHTF-H1-BqsqtmxClear-L24-M2-R48-TS48`, not admitted. Near 0.61%/day: false.

Cloud screen SHA: `6cd9b268773bf40ab7107b46c17f9683b40aec7e`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_quarter_to_max_htf_2026_12_12/`

## Stack

Opened from accepted #1248 head `ab9f86c1914218d05cd7ce0741ab3887eadf9d1b`. Git base `cursor/broker-quoted-spread-first-to-max-htf-3a4a`. Not stacked on held #1246, held #1223, or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal
