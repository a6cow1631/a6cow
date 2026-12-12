# Broker quoted-spread first-to-max HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal. Cloud screen was not run.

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
- Cloud screen was not run
- Cloud screen is not the seal

## Local screen

Local desk seal on DESKTOP-PKSLKH3. Cloud screen was not run and is not the seal.
Identity, near-constant, geometry, neighbor, Spearman rescale, desk inversion, locked H4 look=12, and live H1 maxdiff were rechecked on handed head `fdd3ca062c659cc0569989a1e2f0e038f4196006` before the screen. Geometry assert GEOM_OK. Strategy calls `compute_bqsftmx_z_level(bars, look)`. Live series matches the written rebuild, maxdiff 0, at min_children=8 and at screen min_children=4. Inside the look window, the level is the first resampled broker spread minus the max of the finite spreads in that same window. The level stays in broker-spread points. A window is dropped when the first spread is not finite, or when fewer than 4 finite spreads remain. Floor -42.0. LOOK_H1=24. LOOK_H4=12. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

Local min_children=8 reprint matched the wait-note identity figures. EURUSD H1 bars 8342. EURUSD n=8318, median -42.0, std 29.303929850985423, IQR 20.0, near-median 0.022120702091849003. XAUUSD H1 bars 8332. XAUUSD n=8308, median 0.0, std 106.84579720370505, IQR 80.0, near-median 0.6106162734713529. Nearly constant did not fire. H4 look=12 finite EURUSD 2148, XAUUSD 2243. H4 rebuild maxdiff 0.

Named wait-note raw reprints matched. EURUSD sealed #1247 change-threequarter-to-max 192.0, sealed #1233 first-to-mean 179.29166666666666, held change-threequarter-to-mean 366.95652173913044, sealed #1228 window range 384.0. XAUUSD sealed #1247 change-threequarter-to-max 1446.0, sealed #1233 first-to-mean 1385.75, held change-threequarter-to-mean 2766.2608695652175, sealed #1228 window range 2892.0.

Local screen H1 resample min_children=4. Seed 1223, 20000 pairs. EURUSD H1 bars 8344. EURUSD n=8320, median -42.0, std 29.186423341361454, IQR 20.0, near-median 0.022115384615384617. XAUUSD H1 bars 8341. XAUUSD n=8317, median 0.0, std 196.33680916639534, IQR 80.0, near-median 0.6107971624383792. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160. Nearly constant did not fire.

Accepted rematch figures rematched before the screen. Smallest overlap maxdiff 55.28993055555554. Nearest |Spearman| 0.9716753802500993. Inversion range 0.019973368841544607 to 0.9809808102345415.

Hold if live maxdiff is 0 versus a sealed or held series, or if |Spearman| ≥0.995, or if a defined pair inversion with any usable pair is ≤0.01 or ≥0.99, or a nearly constant level, or neighbor mean abs below 0.20. REPRINT_COUNT 0. IDENTITY_HOLD False. GEOMETRY_HOLD False. RESCALE_COUNT 0. NEIGHBOR_COUNT 0. LIVE_MAXDIFF_MEASURED True. SCREEN_OK True. HOLD False.
- Highest measured absolute Spearman is 0.9716753802500993, EURUSD wait-note raw versus sealed #1233 first-to-mean, inversion 0.019973368841544607, usable 17273. Absolute Spearman stayed below 0.995. Screen-resample best raw Spearman is 0.9715516215476265 EURUSD versus sealed first-to-mean. Screen-resample best rolling-level Spearman is 0.9651491386780849 EURUSD and 0.9692492906349942 XAUUSD versus sealed change-threequarter-to-max.
- Highest measured defined inversion is 0.9809808102345415, XAUUSD wait-note raw versus sealed #1228 window range, usable 11725. Lowest measured defined inversion is 0.019973368841544607, EURUSD wait-note raw versus sealed #1233 first-to-mean, usable 17273. A finite inversion with any usable pair stayed defined. Defined pair inversion stayed inside 0.01 and 0.99. Screen-resample EURUSD inversion versus sealed first-to-mean is 0.020025539818899468, usable 17228. Screen-resample XAUUSD inversion versus sealed window range is 0.9800256081946223, usable 11715.
- Min_children=8 nearest raw mean abs is sealed change-threequarter-to-max on EURUSD at 7.232387593171436 and on XAUUSD at 11.144679826673086. Both stay at or above 0.20.
- Screen resample min_children=4 nearest raw mean abs is sealed change-threequarter-to-max on EURUSD at 7.245072115384615 and on XAUUSD at 12.207045809787182. Both stay at or above 0.20.
- Smallest finite overlap maxdiff remains 55.28993055555554, EURUSD rolling level versus sealed #1247 change-threequarter-to-max. That figure is not 0. The accepted wait-note rematch of that pair is 55.28993055555554, n=8272, disagree 8268, Spearman 0.9653469807015673, inversion 0.065097443685143, usable 19755. Screen-resample rolling level rematched the same figure, n=8274, disagree 8271, Spearman 0.9651491386780849, inversion 0.06492650785605676. Raw EURUSD versus sealed #1247 overlap maxdiff stayed 192.0. Smallest wait-note and screen-resample raw overlap maxdiff stayed 179.29166666666666 versus sealed #1233 first-to-mean.

The monotonic rescale hold did not fire. The cloud screen is not the desk seal.

Local prescreen hits **1/6**. EURUSD H1 Fail n_is=81 e_is=-0.06515494050508981; Clear n_is=28 e_is=0.315302127490616; Both n_is=86 e_is=0.01920362712904091. XAUUSD H1 Fail n_is=17 e_is=-0.4775473717789817; Clear n_is=6 e_is=-0.04954626483722924; Both n_is=17 e_is=-0.34366391189605455. EURUSD Both has n_is>=50 and e_is>0, so the full 24 opened. The local screen used the standing H1 resample min_children=4. Cloud screen was not run. That absence does not make a cloud screen the seal.

Status: `THICK_EDGE_BQSFTMXHTF_ZERO_FAMILY_EXHAUSTED` **0/24**. Declared 24. Best positive OOS proxy is 0.0002764431620514317, about 0.0276%/day, on `EURUSD-BQSFTMXHTF-H4-BqsftmxClear-L12-M1-R18-TS18`, n_is=18, e_is=-0.30432944220605035, e_oos=0.5642128147702484, not admitted, below 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_bqsftmx_seal_run.log`. Local recheck log `research/evidence/_bqsftmx_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_broker_quoted_spread_first_to_max_htf_2026_12_12/`. Local screen finished 2026-12-13 05:19 HKT.

Runner next family, not opened: `none-broker-quoted-spread-first-to-max-opened-this-tip`. LOOK_H4 stayed 12.
Cloud screen was not run. The following commit records the local seal SHA. The screen commit is not moved.
Local seal commit `ff3b7c6b2feb421e88069c78377e228e54252c28`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal.
Do not reseal #1247. Do not reseal held #1246. Held #1219, held #1223, held #1246, and held change-threequarter-to-mean were not stacked as unique commits. #1247 was not resealed.
