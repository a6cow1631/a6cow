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

## Local screen

Local desk seal on DESKTOP-PKSLKH3. Cloud ZERO_FAMILY_EXHAUSTED 0/24 is not the seal. Cloud screen SHA `5a376666684947664d297fda8ccd657eba2956cb`.
Identity, near-constant, geometry, neighbor, Spearman rescale, desk inversion, locked H4 look=12, and live H1 maxdiff were rechecked on handed head `dc5b341a01487e347a679611ccfb16250c7d79ec` before the screen. Geometry assert GEOM_OK. Strategy calls `compute_bqsltmx_z_level(bars, look)`. Live series matches the written rebuild, maxdiff 0, at min_children=8 and at screen min_children=4. Inside the look window, the level is the last resampled broker spread minus the max of the finite spreads in that same window. The last spread is `spread[i]`. The level stays in broker-spread points. A window is dropped when that last spread is not finite, or when fewer than 4 finite spreads remain. Floor -42.0. LOOK_H1=24. LOOK_H4=12. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

Local min_children=8 reprint matched the wait-note identity figures. EURUSD H1 bars 8342. EURUSD n=8318, median -42.0, std 29.685351764906077, IQR 20.0, near-median 0.022120702091849003. XAUUSD H1 bars 8332. XAUUSD n=8308, median 0.0, std 106.40799618150115, IQR 80.0, near-median 0.6008666345690901. Nearly constant did not fire. H4 look=12 finite EURUSD 2148, XAUUSD 2243. H4 rebuild maxdiff 0.

Named wait-note raw reprints matched. EURUSD sealed #1249 quarter-to-max 192.0, sealed #1248 first-to-max 192.0, sealed #1231 last-to-mean 179.29166666666666, sealed #1247 change-threequarter-to-max 184.0, held change-threequarter-to-mean 358.95652173913044, sealed #1228 window range 384.0. XAUUSD sealed #1249 quarter-to-max 1446.0, sealed #1248 first-to-max 1446.0, sealed #1231 last-to-mean 1385.75, sealed #1247 change-threequarter-to-max 1446.0, held change-threequarter-to-mean 2766.2608695652175, sealed #1228 window range 2892.0.

Local screen H1 resample min_children=4. Seed 1223, 20000 pairs. EURUSD H1 bars 8344. EURUSD n=8320, median -42.0, std 29.56922690354034, IQR 20.0, near-median 0.022115384615384617. XAUUSD H1 bars 8341. XAUUSD n=8317, median 0.0, std 195.240814228872, IQR 80.0, near-median 0.6008176025009018. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160. Nearly constant did not fire.

Accepted rematch figures rematched before the screen. Smallest overlap maxdiff 29.35243055555555. Nearest |Spearman| 0.992206422893202. Inversion range 0.017112361505887814 to 0.9814023624026137.

Hold if live maxdiff is 0 versus a sealed or held series, or if |Spearman| ≥0.995, or if a defined pair inversion with any usable pair is ≤0.01 or ≥0.99, or a nearly constant level, or neighbor mean abs below 0.20. REPRINT_COUNT 0. IDENTITY_HOLD False. GEOMETRY_HOLD False. RESCALE_COUNT 0. NEIGHBOR_COUNT 0. LIVE_MAXDIFF_MEASURED True. SCREEN_OK True. HOLD False.
- Highest measured absolute Spearman is 0.992206422893202, EURUSD wait-note rolling level versus sealed #1249 quarter-to-max, inversion 0.025256870982436605, usable 19757. Absolute Spearman stayed below 0.995. Screen-resample best raw Spearman is 0.979450661708053 EURUSD versus sealed last-to-mean and 0.9264828002385378 XAUUSD versus held high-time. Screen-resample best rolling-level Spearman is 0.9921929774797532 EURUSD and 0.9815986656037776 XAUUSD versus sealed quarter-to-max.
- Highest measured defined inversion is 0.9814023624026137, XAUUSD wait-note raw versus sealed #1228 window range, usable 11937. Lowest measured defined inversion is 0.017112361505887814, EURUSD screen-resample raw versus sealed #1231 last-to-mean, usable 17239. A finite inversion with any usable pair stayed defined. Defined pair inversion stayed inside 0.01 and 0.99. Wait-note EURUSD raw Spearman versus sealed last-to-mean is 0.979545592149368, desk inversion 0.017526608051827857, usable 17288. Screen-resample XAUUSD inversion versus sealed window range is 0.9812463207467833, usable 11891. Wait-note rolling-level Spearman versus sealed quarter-to-max stayed 0.992206422893202.
- Min_children=8 nearest raw mean abs is sealed first-to-max on EURUSD at 5.077542678528492 and on XAUUSD at 7.436687530091478. Both stay at or above 0.20.
- Screen resample min_children=4 nearest raw mean abs is sealed first-to-max on EURUSD at 5.0859375 and on XAUUSD at 8.196224600216425. Both stay at or above 0.20.
- Smallest finite overlap maxdiff remains 29.35243055555555, EURUSD rolling level versus sealed #1247 change-threequarter-to-max. That figure is not 0. The accepted wait-note rematch of that pair is 29.35243055555555, n=8272, disagree 8269. Screen-resample rolling level rematched the same figure, n=8274, disagree 8272. Raw EURUSD versus sealed #1247 overlap maxdiff stayed 184.0. Smallest wait-note and screen-resample raw overlap maxdiff stayed 179.29166666666666 versus sealed #1231 last-to-mean.

The monotonic rescale hold did not fire. The cloud screen is not the desk seal.

Local prescreen hits **2/6**. EURUSD H1 Fail n_is=80 e_is=0.015642939152277692; Clear n_is=30 e_is=0.33914815096597056; Both n_is=84 e_is=0.01751090364345395. XAUUSD H1 Fail n_is=20 e_is=0.25553529765502114; Clear n_is=8 e_is=-0.2995462648372296; Both n_is=20 e_is=0.25553529765502114. The full 24 opened. Remaining 18 cells also failed. Pass 0/24. The local cell counts matched the cloud figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status: `THICK_EDGE_BQSLTMXHTF_ZERO_FAMILY_EXHAUSTED` **0/24**. Declared 24. Best positive OOS proxy is 0.00040252627422059534, about 0.0403%/day, on `XAGUSD-BQSLTMXHTF-H1-BqsltmxFail-L24-M2-R48-TS48`, n_is=145, e_is=-0.08741433834216553, e_oos=0.45958810068649636, not admitted, below 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_bqsltmx_seal_run.log`. Local recheck log `research/evidence/_bqsltmx_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_broker_quoted_spread_last_to_max_htf_2026_12_12/`. Local screen finished 2026-12-13 05:56 HKT.

Runner next family, not opened: `none-broker-quoted-spread-last-to-max-opened-this-tip`. LOOK_H4 stayed 12.
Cloud screen commit `5a376666684947664d297fda8ccd657eba2956cb`. The following commit records the local seal SHA. The screen commit is not moved.
Local seal commit `0b6716b85222a2e22fd236e7f15944a60ed3a2da`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal.
Do not reseal #1249, #1248, or #1247. Do not reseal held #1246. Held #1219, held #1223, held #1246, and held change-threequarter-to-mean were not stacked as unique commits. #1249 was not resealed.
