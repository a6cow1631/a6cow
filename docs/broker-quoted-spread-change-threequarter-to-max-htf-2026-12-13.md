# Broker quoted-spread change-threequarter-to-max HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-change-threequarter-to-max-htf`

## Frozen definition

Inside the look window, the change series is the absolute first difference of the resampled broker spread. The level is the third-quarter absolute change in that window minus the max of the finite absolute changes in the same window. The third-quarter index is `(3 * diffs.size) // 4`. The level stays in broker-spread points. A window is dropped when the third-quarter absolute change is not finite, or when fewer than 4 finite absolute changes remain. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqsctqtx_z|>=1.50` and `level>=BQSCTQTX_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `-40.0`. Modes are `BqsctqtxFail`, `BqsctqtxClear`, `BqsctqtxBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | -40.0 | 30.646645978191035 | 20.0 | 0.33782159172878096 |
| XAUUSD | 8308 | 0.0 | 102.3449363091368 | 28.0 | 0.587385652383245 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **34.86631944444445**, not 0. That overlap is EURUSD rolling level versus sealed #1228 window range. Desk largest |Spearman| 0.9614624110439434, nearest defined inversion 0.9751522132631233, usable 12154.

This cloud screen is not the seal. Local desk seal follows.

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_change_threequarter_to_max_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 1/6. Escalate full 24: true.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 127 | -0.1106 | -0.2967 | -0.001290 |
| EURUSD H1 Clear | 59 | 0.1409 | -0.1580 | -0.000261 |
| EURUSD H1 Both | 131 | -0.0950 | -0.3211 | -0.001416 |
| XAUUSD H1 Fail | 25 | 0.3116 | -0.0146 | -0.000060 |
| XAUUSD H1 Clear | 13 | 0.1043 | 0.5868 | 0.000377 |
| XAUUSD H1 Both | 25 | 0.0305 | -0.0714 | -0.000297 |

Status `THICK_EDGE_BQSCTQTXHTF_ZERO_FAMILY_EXHAUSTED`. IS-stable pass 0/24. Best positive OOS proxy `0.0003774235490083752` on `XAUUSD-BQSCTQTXHTF-H1-BqsctqtxClear-L24-M2-R48-TS48`, about 0.0377%/day, not admitted. Near 0.61%/day: false.

Cloud screen SHA: `c820e41dd72fc5fb0f65e8f2736ac1f42044d644`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_change_threequarter_to_max_htf_2026_12_12/`

## Stack

Opened from accepted #1245 head `4a348bc59ac0bc64fe43184629aff135f2753fa5`. Git base `cursor/broker-quoted-spread-change-quarter-to-mean-htf-3a4a`. Not stacked on #1242, held #1223, held #1219, held #1246, or held change-threequarter-to-mean.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal
