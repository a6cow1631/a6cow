# Broker quoted-spread abs-mid-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-abs-mid-to-mean-htf`

## Frozen definition

Inside the look window, the level is the absolute gap from the mid broker spread to the window mean of the finite spreads. Mid is `window[window.size // 2]`. A window is dropped when the mid spread is not finite, or when fewer than 4 finite spreads remain. The level stays in broker-spread points. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqsamtm_z|>=1.50` and `level>=BQSAMTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `1.833333333333334`. Modes are `BqsamtmFail`, `BqsamtmClear`, `BqsamtmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | 1.833333333333334 | 11.62499281475029 | 1.083333333333334 | 0.03594614089925463 |
| XAUUSD | 8308 | 0.0 | 27.344333721600584 | 3.3333333333333144 | 0.5456186807896004 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243. Neighbor wait-note nearest compared mean abs: EURUSD 3.3478166952411836 tick-volume MAD ratio, XAUUSD 4.714675221368612 sealed mean-abs-change.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **15.243294585346215**, not 0. That overlap is EURUSD rolling level versus sealed #1237 change-first-to-mean. Nearest |Spearman| 0.9903908483018812. Inversion range 0.031746031746031744 to 0.9377756001959824, inside 0.01 and 0.99. USABLE_1_OR_2 0.

Desk note: `internal/broker-quoted-spread-abs-mid-to-mean-live-maxdiff-2026-12-13.md`.

This cloud screen is not the seal. Local desk seal follows.

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_abs_mid_to_mean_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 0/6. Escalate full 24: false.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 7 | -0.3029 | 0.0000 | 0.000000 |
| EURUSD H1 Clear | 3 | -0.1600 | 0.0000 | 0.000000 |
| EURUSD H1 Both | 7 | -0.7314 | 0.0000 | 0.000000 |
| XAUUSD H1 Fail | 45 | -0.0831 | -0.0640 | -0.000060 |
| XAUUSD H1 Clear | 15 | -0.2107 | 0.1779 | 0.000073 |
| XAUUSD H1 Both | 48 | -0.1809 | -0.0335 | -0.000031 |

Status `THICK_EDGE_BQSAMTMHTF_PRESCREEN_FAIL`. Best positive OOS proxy `7.279958623620409e-05` on `XAUUSD-BQSAMTMHTF-H1-BqsamtmClear-L24-M2-R48-TS48`, not admitted. Near 0.61%/day: false.

Cloud screen SHA: `e5e3a4d88324b1940c74f981311e659e6e5c1086`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_abs_mid_to_mean_htf_2026_12_12/`

## Stack

Opened from accepted #1252 head `1bfec1c92894a1822644c559730dbc8a19e1bcd0`. Git base `cursor/broker-quoted-spread-mean-abs-change-htf-3a4a`. Not stacked on held #1246, held #1223, or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal
