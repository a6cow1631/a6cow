# Broker quoted-spread first-to-max HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal. This commit does not screen and does not seal.

Family: `broker-quoted-spread-first-to-max-htf`

## Frozen definition

Inside the look window, the level is the first resampled broker spread minus the max of the finite spreads in that same window. The level stays in broker-spread points. A window is dropped when the first spread is not finite, or when fewer than 4 finite spreads remain. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqsftmx_z|>=1.50` and `level>=BQSFTMX_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `-42.0`. Modes are `BqsftmxFail`, `BqsftmxClear`, `BqsftmxBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | -42.0 | 29.303929850985423 | 20.0 | 0.022120702091849003 |
| XAUUSD | 8308 | 0.0 | 106.84579720370505 | 80.0 | 0.6106162734713529 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243. This rematch is not a screen.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **55.28993055555554**, not 0. That overlap is EURUSD rolling level versus sealed #1247 change-threequarter-to-max. No inversion at or below 0.01 or at or above 0.99. Nearest |Spearman| 0.9716753802500993. Nearest defined inversion 0.9809808102345415. Smallest defined inversion 0.019973368841544607.

Desk note: `internal/broker-quoted-spread-first-to-max-live-maxdiff-2026-12-13.md`.

## Stack

Opened from accepted #1247 head `f087b45eeba4ac9af19330e4cd8897117068bb51`. Git base `cursor/broker-quoted-spread-change-threequarter-to-max-htf-3a4a`. Not stacked on held #1246, held #1223, or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Do not seal
- Cloud screen was not run on this handoff
- Cloud screen is not the seal
