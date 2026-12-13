# Broker quoted-spread abs-threequarter-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-abs-threequarter-to-mean-htf`

## Frozen definition

Inside the look window, the level is the absolute gap from the three-quarter broker spread to the window mean of the finite spreads. The three-quarter index is `(3 * window.size) // 4`. A window is dropped when the three-quarter spread is not finite, or when fewer than 4 finite spreads remain. The level stays in broker-spread points. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqsatqtm_z|>=1.50` and `level>=BQSATQTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `1.833333333333334`. Modes are `BqsatqtmFail`, `BqsatqtmClear`, `BqsatqtmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | 1.833333333333334 | 11.884654162055483 | 1.083333333333334 | 0.03594614089925463 |
| XAUUSD | 8308 | 0.0 | 27.725464707523898 | 3.3333333333333144 | 0.545739046701974 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243. Neighbor wait-note nearest compared mean abs: EURUSD 3.4198019587645327 tick-volume MAD ratio, XAUUSD 4.888006060162024 sealed mean-abs-change. Screen nearest EURUSD 3.419110506816462 tick-volume MAD ratio, XAUUSD 5.513573996337169 sealed mean-abs-change.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **9.144675925925931**, not 0. That overlap is EURUSD rolling level versus sealed #1254 abs-quarter-to-mean. Highest wait-note |Spearman| 0.9936090000490616. Note highest |Spearman| 0.9939513348833737 is the screen figure and stays below 0.995. Lowest wait-note defined inversion 0.024858553027567114. Note lowest defined inversion 0.02414789834999398, usable 16606. Standing inversion on that pair rematched 0.02408912978018669, usable 16605. Lowest defined raw inversion 0.0310122878876536. Highest defined inversion 0.9289126853377265. Inversion stayed inside 0.01 and 0.99. USABLE_1_OR_2 0.

Desk note: `internal/broker-quoted-spread-abs-threequarter-to-mean-live-maxdiff-2026-12-13.md`.

This cloud screen is not the seal. Do not ask the desk to seal yet.

## Stack

Opened from accepted #1254 head `60ad149b510ad801de8cc308eabd805fe794fc8e`. Git base `cursor/broker-quoted-spread-abs-quarter-to-mean-htf-3a4a`. Not stacked on held #1246, held #1223, or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal
