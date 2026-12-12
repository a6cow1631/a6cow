# Broker quoted-spread last-to-max HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-last-to-max-htf`

## Frozen definition

Inside the look window, the level is the last resampled broker spread minus the max of the finite spreads in that same window. The last spread is the spread at the current bar. The level stays in broker-spread points. A window is dropped when the last spread is not finite, or when fewer than 4 finite spreads remain. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqsltmx_z|>=1.50` and `level>=BQSLTMX_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `-42.0`. Modes are `BqsltmxFail`, `BqsltmxClear`, `BqsltmxBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | -42.0 | 29.685351764906077 | 20.0 | 0.022120702091849003 |
| XAUUSD | 8308 | 0.0 | 106.40799618150115 | 80.0 | 0.6008666345690901 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243. Neighbor wait-note nearest sealed first-to-max mean abs: EURUSD 5.077542678528492, XAUUSD 7.436687530091478.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **29.35243055555555**, not 0. That overlap is EURUSD rolling level versus sealed #1247 change-threequarter-to-max. Nearest |Spearman| 0.992206422893202. Inversion stayed inside 0.01 and 0.99.

Desk note: `internal/broker-quoted-spread-last-to-max-live-maxdiff-2026-12-13.md`.

This cloud screen is not the seal. Local desk seal follows.

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_last_to_max_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 2/6. Escalate full 24: true. Remaining 18 cells also failed. Pass 0/24. Status `THICK_EDGE_BQSLTMXHTF_ZERO_FAMILY_EXHAUSTED`.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 80 | 0.0156 | -0.4318 | -0.001402 |
| EURUSD H1 Clear | 30 | 0.3391 | -0.2087 | -0.000192 |
| EURUSD H1 Both | 84 | 0.0175 | -0.5244 | -0.001799 |
| XAUUSD H1 Fail | 20 | 0.2555 | -0.0655 | -0.000207 |
| XAUUSD H1 Clear | 8 | -0.2995 | -0.4495 | -0.000263 |
| XAUUSD H1 Both | 20 | 0.2555 | -0.0655 | -0.000207 |
| EURUSD H4 Fail | 79 | -0.0631 | -0.6146 | -0.001242 |
| EURUSD H4 Clear | 22 | -0.3101 | 0.8626 | 0.000370 |
| EURUSD H4 Both | 80 | -0.1096 | -0.4547 | -0.000919 |
| GBPUSD H1 Fail | 20 | -0.0088 | -0.5113 | -0.000344 |
| GBPUSD H1 Clear | 15 | -0.1105 | 1.0770 | 0.000264 |
| GBPUSD H1 Both | 20 | -0.1588 | -0.1734 | -0.000127 |
| GBPUSD H4 Fail | 34 | 0.2368 | -0.6412 | -0.000746 |
| GBPUSD H4 Clear | 11 | -0.2350 | 0.7784 | 0.000143 |
| GBPUSD H4 Both | 35 | 0.2087 | -0.6412 | -0.000746 |
| XAUUSD H4 Fail | 14 | -0.2781 | -0.2037 | -0.000512 |
| XAUUSD H4 Clear | 5 | 0.5913 | -0.1946 | -0.000068 |
| XAUUSD H4 Both | 14 | -0.3270 | -0.1272 | -0.000335 |
| XAGUSD H1 Fail | 145 | -0.0874 | 0.4596 | 0.000403 |
| XAGUSD H1 Clear | 27 | -0.2945 | 0.0000 | 0.000000 |
| XAGUSD H1 Both | 150 | -0.0863 | 0.4596 | 0.000403 |
| XAGUSD H4 Fail | 116 | -0.2119 | -0.7260 | -0.000551 |
| XAGUSD H4 Clear | 9 | -0.3177 | 0.0000 | 0.000000 |
| XAGUSD H4 Both | 119 | -0.2606 | -0.7260 | -0.000551 |

Best positive OOS proxy `0.00040252627422059534` on `XAGUSD-BQSLTMXHTF-H1-BqsltmxFail-L24-M2-R48-TS48`, not admitted. Near 0.61%/day: false.

Cloud screen SHA: `5a376666684947664d297fda8ccd657eba2956cb`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_last_to_max_htf_2026_12_12/`

## Stack

Opened from accepted #1249 head `08152116a36a3dd55e4b95a37884a6a3b9d3b753`. Git base `cursor/broker-quoted-spread-quarter-to-max-htf-3a4a`. Not stacked on held #1246, held #1223, or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal
