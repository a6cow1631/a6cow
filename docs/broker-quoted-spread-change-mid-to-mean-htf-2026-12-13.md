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

This cloud screen is not the seal. Local desk seal follows.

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

## Local screen

Local desk seal on DESKTOP-PKSLKH3. Cloud PRESCREEN_FAIL 0/6 is not the seal. Cloud screen SHA `8460388a324bd53f227a5f152f2a190de3b8b649`.
Identity, near-constant, geometry, neighbor, Spearman rescale, desk inversion, locked H4 look=12, and live H1 maxdiff were rechecked on handed head `89bc15e8b19204287eaf0e7e6cf844c7abcfaca9` before the screen. Geometry assert GEOM_OK. Strategy calls `compute_bqscmtm_z_level(bars, look)`. Live series matches the written rebuild, maxdiff 0, at min_children=8 and at screen min_children=4. Inside the look window, the change series is the absolute first difference of the resampled broker spread. The level is the middle absolute change in that window minus the mean of the finite absolute changes in the same window. The middle index is `diffs.size // 2`. The level stays in broker-spread points. A window is dropped when the middle absolute change is not finite, or when fewer than 4 finite absolute changes remain. Floor -3.4782608695652173. LOOK_H1=24. LOOK_H4=12. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

Local min_children=8 reprint matched the wait-note identity figures. EURUSD H1 bars 8342. EURUSD n=8318, median -3.4782608695652173, std 16.532257316654743, IQR 1.4782608695652173, near-median 0.30247655686463093. XAUUSD H1 bars 8332. XAUUSD n=8308, median 0.0, std 32.49600064068065, IQR 3.4782608695652173, near-median 0.5451372171401059. Nearly constant did not fire. H4 look=12 finite EURUSD 2148, XAUUSD 2243. H4 rebuild maxdiff 0.

Named wait-note raw reprints matched. EURUSD sealed #1237 change first-to-mean 192.0, sealed #1235 change last-to-mean 192.0, sealed #1233 first-to-mean 192.59601449275362, sealed #1231 last-to-mean 250.92572463768113, sealed #1228 window range 209.43478260869566, sealed #1225 change-time 174.57142857142856. XAUUSD sealed #1237 change first-to-mean 1446.0, sealed #1235 change last-to-mean 1446.0, sealed #1233 first-to-mean 1448.6195652173913, sealed #1231 last-to-mean 1448.6195652173913, sealed #1228 window range 1571.7391304347825, sealed #1225 change-time 1319.7608695652175.

Local screen H1 resample min_children=4. Seed 1223, 20000 pairs. EURUSD H1 bars 8344. EURUSD n=8320, median -3.4782608695652173, std 16.540929738534608, IQR 1.4782608695652173, near-median 0.30480769230769234. XAUUSD H1 bars 8341. XAUUSD n=8317, median 0.0, std 56.05301266668397, IQR 3.4782608695652173, near-median 0.5452687267043405. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160. Nearly constant did not fire.

Hold if live maxdiff is 0 versus a sealed or held series, or if |Spearman| ≥0.995, or if pair inversion ≤0.01 or ≥0.99, or a nearly constant level, or neighbor mean abs below 0.20. REPRINT_COUNT 0. IDENTITY_HOLD False. GEOMETRY_HOLD False. RESCALE_COUNT 0. NEIGHBOR_COUNT 0. LIVE_MAXDIFF_MEASURED True. SCREEN_OK True. HOLD False.
- Highest measured absolute Spearman is 0.988120, XAUUSD screen-resample rolling level versus sealed #1235 change last-to-mean, inversion 0.039013, usable 16610. Absolute Spearman stayed below 0.995.
- Highest measured inversion is 0.862192, EURUSD wait-note raw versus sealed #1228 window range. Lowest measured inversion is 0.039013, the same XAUUSD screen-resample rolling level pair, usable 16610. Pair inversion stayed inside 0.01 and 0.99.
- Min_children=8 nearest raw mean abs is sealed #1221 on EURUSD at 8.230195328021415 and sealed #1226 on XAUUSD at 8.574309823176542. Both stay at or above 0.20.
- Screen resample min_children=4 nearest raw mean abs is sealed #1221 on EURUSD at 8.246280983095854 and held median-step on XAUUSD at 9.794985489816726. Both stay at or above 0.20.
- Smallest finite overlap maxdiff remains 14.317557367149755, EURUSD rolling level versus sealed #1235 change last-to-mean. That figure is not 0. The accepted wait-note rematch of that pair is 14.317557367149755. Smallest wait-note and screen-resample raw overlap maxdiff stayed 171.20845690012132 versus sealed min-ratio.

The monotonic rescale hold did not fire. The cloud screen is not the desk seal.

Local prescreen hits **0/6**. EURUSD H1 Fail n_is=221 e_is=-0.21301761500323793; Clear n_is=30 e_is=-0.3599999999999975; Both n_is=221 e_is=-0.21301761500323793. XAUUSD H1 Fail n_is=75 e_is=-0.039945762332113; Clear n_is=10 e_is=-0.1495462648372296; Both n_is=76 e_is=-0.08481410802574564. The full 24 did not open. The local cell counts matched the cloud figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status: `THICK_EDGE_BQSCMTMHTF_PRESCREEN_FAIL` **0/6**. Declared 24. Best positive OOS proxy is 0.00030577576622580675, about 0.0306%/day, on `EURUSD-BQSCMTMHTF-H1-BqscmtmFail-L24-M2-R48-TS48`, n_is=221, e_is=-0.21301761500323793, e_oos=0.04497490155135584, not admitted, below 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_bqscmtm_seal_run.log`. Local recheck log `research/evidence/_bqscmtm_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_broker_quoted_spread_change_mid_to_mean_htf_2026_12_12/`. Local screen finished 2026-12-13 03:08 HKT.

Runner next family, not opened: `none-broker-quoted-spread-change-mid-to-mean-opened-this-tip`. LOOK_H4 stayed 12.
Cloud screen commit `8460388a324bd53f227a5f152f2a190de3b8b649`. The following commit records the local seal SHA. The screen commit is not moved.
Local seal commit `320dbb9807b6ab2b99518ba4b91bd3de9891f3a7`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal.
Do not merge #1237 or #1238.
Do not reseal #1237 or #1238. Held #1223 and held #1219 were not sealed.
