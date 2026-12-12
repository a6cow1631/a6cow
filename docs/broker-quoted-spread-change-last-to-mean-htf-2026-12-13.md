# Broker quoted-spread change last-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-change-last-to-mean-htf`

## Frozen definition

Inside the look window, the change series is the absolute first difference of the resampled broker spread. The level is the last absolute change in that window minus the mean of the finite absolute changes in the same window. The level stays in broker-spread points. A window is dropped when either of the last two spreads is not finite, or when fewer than 4 finite absolute changes remain. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqscltm_z|>=1.50` and `level>=BQSCLTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `-3.4782608695652173`. Modes are `BqscltmFail`, `BqscltmClear`, `BqscltmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | -3.4782608695652173 | 16.937593019269404 | 1.652173913043478 | 0.3176244289492666 |
| XAUUSD | 8308 | 0.0 | 33.0458136695375 | 2.608695652173913 | 0.5451372171401059 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **31.859465251348134**, not 0. That overlap is EURUSD rolling level versus sealed half-window min ratio.

This cloud screen is not the seal. Desk will seal locally.

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_change_last_to_mean_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 0/6. Escalate full 24: false.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 221 | -0.2589 | -0.1735 | -0.001169 |
| EURUSD H1 Clear | 24 | -0.4810 | -0.3700 | -0.000317 |
| EURUSD H1 Both | 221 | -0.2589 | -0.1735 | -0.001169 |
| XAUUSD H1 Fail | 78 | -0.1214 | 0.1522 | 0.000534 |
| XAUUSD H1 Clear | 5 | -0.0818 | -1.0495 | -0.000123 |
| XAUUSD H1 Both | 79 | -0.1096 | 0.1522 | 0.000534 |

Status `THICK_EDGE_BQSCLTMHTF_PRESCREEN_FAIL`. Best positive OOS proxy `0.0005340710727954289` on `XAUUSD-BQSCLTMHTF-H1-BqscltmFail-L24-M2-R48-TS48`, not admitted. Near 0.61%/day: false.

Cloud screen SHA: `e28e0d98e2e6e12ac4acce03a0bc22af0ac78a15`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_change_last_to_mean_htf_2026_12_12/`

## Stack

Opened from accepted #1233 head `32fec42dbc5bf98734058e06556090dcdbceb622`. Git base `cursor/broker-quoted-spread-first-to-mean-htf-3a4a`. Not stacked on held #1223 or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal

## Local screen

Local desk seal on DESKTOP-PKSLKH3. Cloud screen is not the seal.
Identity, near-constant, geometry, neighbor, Spearman rescale, desk inversion, locked H4 look=12, and live H1 maxdiff recheck cleared before the screen. Geometry assert GEOM_OK. Strategy calls `compute_bqscltm_z_level(bars, look)`. Live series matches the written rebuild, maxdiff 0, at min_children=8 and at screen min_children=4. Inside the look window, the change series is the absolute first difference of the resampled broker spread. The level is the last absolute change in that window minus the mean of the finite absolute changes in the same window. The level stays in broker-spread points. A window is dropped when either of the last two spreads is not finite, or when fewer than 4 finite absolute changes remain. Floor -3.4782608695652173. LOOK_H1=24. LOOK_H4=12. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

Local min_children=8 reprint matched the wait-note identity figures. EURUSD H1 bars 8342. EURUSD n=8318, median -3.4782608695652173, std 16.937593019269404, IQR 1.652173913043478, near-median 0.3176244289492666. XAUUSD H1 bars 8332. XAUUSD n=8308, median 0.0, std 33.0458136695375, IQR 2.608695652173913, near-median 0.5451372171401059. Nearly constant did not fire. H4 look=12 finite EURUSD 2148, XAUUSD 2243. H4 rebuild maxdiff 0.

Local screen H1 resample min_children=4. Seed 1223, 20000 pairs. EURUSD H1 bars 8344. EURUSD n=8320, median -3.4782608695652173, std 16.94645551983157, IQR 1.652173913043478, near-median 0.3200721153846154. XAUUSD H1 bars 8341. XAUUSD n=8317, median 0.0, std 57.530057950414275, IQR 2.608695652173913, near-median 0.5452687267043405. Nearly constant did not fire. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160.

Hold if live maxdiff is 0 versus a sealed or held series, or if |Spearman| ≥0.995, or if pair inversion ≤0.01 or ≥0.99, or a nearly constant level, or neighbor mean abs below 0.20. REPRINT_COUNT 0. IDENTITY_HOLD False. GEOMETRY_HOLD False. RESCALE_COUNT 0. NEIGHBOR_COUNT 0. LIVE_MAXDIFF_MEASURED True. SCREEN_OK True.
- Highest measured absolute Spearman is 0.986635, XAUUSD screen-resample rolling level versus sealed #1231 last-to-mean, inversion 0.039896, usable 16618. Absolute Spearman stayed below 0.995.
- Highest measured inversion is 0.918267, EURUSD wait-note raw versus held low-time. Lowest measured inversion is 0.039882, XAUUSD wait-note rolling level versus sealed last-to-mean, usable 16624. Pair inversion stayed inside 0.01 and 0.99.
- Min_children=8 nearest mean abs is sealed #1231 last-to-mean on EURUSD at 4.568424161326406 and on XAUUSD at 7.297800094897182. Both stay at or above 0.20.
- Screen resample min_children=4 nearest mean abs is sealed #1231 last-to-mean on EURUSD at 4.576767175306577 and on XAUUSD at 7.921432965133401. Both stay at or above 0.20.
- Smallest finite overlap maxdiff remains 31.859465251348134, EURUSD rolling level versus sealed half-window min ratio. That figure is not 0.

The monotonic rescale hold did not fire. The cloud screen is not the desk seal.

Local prescreen hits **0/6**. EURUSD H1 Fail n_is=221 e_is=-0.25892032271683557; Clear n_is=24 e_is=-0.4810404404694988; Both n_is=221 e_is=-0.25892032271683557. XAUUSD H1 Fail n_is=78 e_is=-0.12142252980170963; Clear n_is=5 e_is=-0.08176196929617319; Both n_is=79 e_is=-0.10957143105300658. No cell has n_is≥50 and e_is>0, so the full 24 stayed closed. The local cell counts matched the cloud prescreen figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status: `THICK_EDGE_BQSCLTMHTF_PRESCREEN_FAIL` **0/6**. Declared 24. Full 24 not opened. Best positive OOS proxy is 0.0005340710727954289, about 0.0534%/day, on `XAUUSD-BQSCLTMHTF-H1-BqscltmFail-L24-M2-R48-TS48`, n_is=78, e_is=-0.12142252980170963, e_oos=0.1522349812593267, not admitted, below 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_bqscltm_seal_run.log`. Local recheck log `research/evidence/_bqscltm_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_broker_quoted_spread_change_last_to_mean_htf_2026_12_12/`. Local screen finished 2026-12-13 02:22 HKT.

Runner next family, not opened: `none-broker-quoted-spread-change-last-to-mean-opened-this-tip`. LOOK_H4 stayed 12.
Cloud screen commit `e28e0d98e2e6e12ac4acce03a0bc22af0ac78a15`. The following commit records the local seal SHA. The screen commit is not moved.
Local seal commit `0f23bea0940bec4588fa18b7fd57e12e4b583ecc`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal.
Do not merge #1233 or #1234.
