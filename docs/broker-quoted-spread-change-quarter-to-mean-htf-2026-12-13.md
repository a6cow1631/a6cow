# Broker quoted-spread change-quarter-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-change-quarter-to-mean-htf`

## Frozen definition

Inside the look window, the change series is the absolute first difference of the resampled broker spread. The level is the first-quarter absolute change in that window minus the mean of the finite absolute changes in the same window. The first-quarter index is `diffs.size // 4`. The level stays in broker-spread points. A window is dropped when the first-quarter absolute change is not finite, or when fewer than 4 finite absolute changes remain. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqscqtm_z|>=1.50` and `level>=BQSCQTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `-3.4782608695652173`. Modes are `BqscqtmFail`, `BqscqtmClear`, `BqscqtmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | -3.4782608695652173 | 16.573409317723247 | 1.4782608695652173 | 0.30247655686463093 |
| XAUUSD | 8308 | 0.0 | 32.45336675382786 | 3.4782608695652173 | 0.5451372171401059 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **12.121754227053136**, not 0. That overlap is EURUSD rolling level versus sealed #1239 change mid-to-mean. Desk largest |Spearman| 0.994985, nearest inversion 0.022451.

This cloud screen is not the seal. Local desk seal follows.

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_change_quarter_to_mean_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 2/6. Escalate full 24: true.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 221 | -0.1101 | -0.2496 | -0.001697 |
| EURUSD H1 Clear | 28 | -0.2883 | -0.2088 | -0.000269 |
| EURUSD H1 Both | 221 | -0.1101 | -0.2496 | -0.001697 |
| XAUUSD H1 Fail | 79 | 0.1711 | -0.0224 | -0.000100 |
| XAUUSD H1 Clear | 13 | -0.4319 | 0.5846 | 0.000239 |
| XAUUSD H1 Both | 81 | 0.2091 | 0.0138 | 0.000062 |

Status `THICK_EDGE_BQSCQTMHTF_ZERO_FAMILY_EXHAUSTED`. IS-stable pass 0/24. Best positive OOS proxy `0.0004271219844239182` on `XAGUSD-BQSCQTMHTF-H1-BqscqtmFail-L24-M2-R48-TS48`, about 0.0427%/day, not admitted. Near 0.61%/day: false.

Cloud screen SHA: `20be68551e767646fb461adc52cacad93ab0b0ef`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_change_quarter_to_mean_htf_2026_12_12/`

## Stack

Opened from accepted #1244 head `607993e4abe1fad6dee6ed3a22398c836e469d89`. Git base `cursor/broker-quoted-spread-threequarter-to-mean-htf-3a4a`. Not stacked on #1242, held #1223, or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal
