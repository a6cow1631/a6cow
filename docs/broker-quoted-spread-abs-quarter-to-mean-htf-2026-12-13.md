# Broker quoted-spread abs-quarter-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-abs-quarter-to-mean-htf`

## Frozen definition

Inside the look window, the level is the absolute gap from the first-quarter broker spread to the window mean of the finite spreads. The quarter index is `window.size // 4`. A window is dropped when the quarter spread is not finite, or when fewer than 4 finite spreads remain. The level stays in broker-spread points. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqsaqtm_z|>=1.50` and `level>=BQSAQTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `1.833333333333334`. Modes are `BqsaqtmFail`, `BqsaqtmClear`, `BqsaqtmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | 1.833333333333334 | 11.844177895875031 | 1.083333333333334 | 0.03606636210627555 |
| XAUUSD | 8308 | 0.0 | 27.617220245335584 | 3.3333333333333144 | 0.5456186807896004 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243. Neighbor wait-note nearest compared mean abs: EURUSD 3.391671259456277 tick-volume MAD ratio, XAUUSD 4.7394540271992085 sealed mean-abs-change. Screen nearest EURUSD 3.39083256698164 tick-volume MAD ratio, XAUUSD 5.365799575864347 sealed mean-abs-change.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **11.131944444444445**, not 0. That overlap is EURUSD rolling level versus sealed #1253 abs-mid-to-mean. Nearest |Spearman| 0.9942646200014962. Desk lowest defined inversion 0.023124171986029146, usable 16606. Standing inversion on that pair rematched 0.023125564588979224, usable 16605. Lowest defined raw inversion 0.029574996348765883. Highest defined inversion 0.9349991834068268. Inversion stayed inside 0.01 and 0.99. USABLE_1_OR_2 0.

Desk note: `internal/broker-quoted-spread-abs-quarter-to-mean-live-maxdiff-2026-12-13.md`.

This cloud screen is not the seal. Local desk seal follows.

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_abs_quarter_to_mean_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 0/6. Escalate full 24: false.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 8 | -0.7850000000000127 | 1.0383713355049 | 0.0001272015927798431 |
| EURUSD H1 Clear | 3 | -0.6471794871794883 | -0.9028571428570816 | -0.000055300480038885476 |
| EURUSD H1 Both | 8 | -0.7850000000000175 | 0.4685714285714591 | 0.00005740049826821787 |
| XAUUSD H1 Fail | 46 | -0.3625136724029782 | -0.3677280830190503 | -0.0004730236182411691 |
| XAUUSD H1 Clear | 15 | -0.5942016160851347 | 0.9032674885830788 | 0.0003168844851939987 |
| XAUUSD H1 Both | 47 | -0.5427068965019178 | -0.23136444665541356 | -0.00029761351591860895 |

Status `THICK_EDGE_BQSAQTMHTF_PRESCREEN_FAIL`. Best positive OOS proxy `0.0003168844851939987` on `XAUUSD-BQSAQTMHTF-H1-BqsaqtmClear-L24-M2-R48-TS48`, not admitted. Near 0.61%/day: false.

Cloud screen SHA: `4474525eacf24c96c2ed4833f9bfc906a7810a79`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_abs_quarter_to_mean_htf_2026_12_12/`

## Stack

Opened from accepted #1253 head `1502ebf536c9a4a42885f709fcef047641841d19`. Git base `cursor/broker-quoted-spread-abs-mid-to-mean-htf-3a4a`. Not stacked on held #1246, held #1223, or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal
