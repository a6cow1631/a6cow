# Broker quoted-spread change mid-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-change-mid-to-mean-htf`

## Frozen definition

Inside the look window, the change series is the absolute first difference of the resampled broker spread. The level is the middle absolute change in that window minus the mean of the finite absolute changes in the same window. The middle index is `diffs.size // 2`. The level stays in broker-spread points. A window is dropped when the middle absolute change is not finite, or when fewer than 4 finite absolute changes remain. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqscmtm_z|>=1.50` and `level>=BQSCMTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `-3.4782608695652173`. Modes are `BqscmtmFail`, `BqscmtmClear`, `BqscmtmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | -3.4782608695652173 | 16.532257316654743 | 1.4782608695652173 | 0.30247655686463093 |
| XAUUSD | 8308 | 0.0 | 32.49600064068065 | 3.4782608695652173 | 0.5451372171401059 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **14.317557367149755**, not 0. That overlap is EURUSD rolling level versus sealed #1235 change last-to-mean.

This cloud screen is not the seal. Desk will seal locally.

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_change_mid_to_mean_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 0/6. Escalate full 24: false.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 221 | -0.2130 | 0.0450 | 0.000306 |
| EURUSD H1 Clear | 30 | -0.3600 | -0.2776 | -0.000289 |
| EURUSD H1 Both | 221 | -0.2130 | 0.0450 | 0.000306 |
| XAUUSD H1 Fail | 75 | -0.0399 | -0.2911 | -0.001243 |
| XAUUSD H1 Clear | 10 | -0.1495 | 0.4505 | 0.000105 |
| XAUUSD H1 Both | 76 | -0.0848 | -0.2043 | -0.000884 |

Status `THICK_EDGE_BQSCMTMHTF_PRESCREEN_FAIL`. Best positive OOS proxy `0.00030577576622580675` on `EURUSD-BQSCMTMHTF-H1-BqscmtmFail-L24-M2-R48-TS48`, not admitted. Near 0.61%/day: false.

Cloud screen SHA: `8460388a324bd53f227a5f152f2a190de3b8b649`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_change_mid_to_mean_htf_2026_12_12/`

## Stack

Opened from accepted #1237 head `2178c4f01a0f884432d838be7b1d6e5bb69c3e01`. Git base `cursor/broker-quoted-spread-change-first-to-mean-htf-3a4a`. Not stacked on held #1223 or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal
