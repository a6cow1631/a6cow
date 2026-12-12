# Broker quoted-spread abs-first-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-abs-first-to-mean-htf`

## Frozen definition

Inside the look window, the level is the absolute difference between the first resampled broker spread and the mean of the finite spreads in that same window. The first spread is the spread at the first bar of the look window. The level stays in broker-spread points. A window is dropped when that first spread is not finite, or when fewer than 4 finite spreads remain. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqsaftm_z|>=1.50` and `level>=BQSAFTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `1.833333333333334`. Modes are `BqsaftmFail`, `BqsaftmClear`, `BqsaftmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | 1.833333333333334 | 12.347715851336213 | 1.083333333333334 | 0.03594614089925463 |
| XAUUSD | 8308 | 0.0 | 28.51739784717145 | 3.3333333333333144 | 0.5454983148772268 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243. Neighbor wait-note nearest compared mean abs: EURUSD 3.493398783398229 tick-volume MAD ratio, XAUUSD 4.800302920879474 held abs-last-to-mean.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **21.492042824074073**, not 0. That overlap is EURUSD rolling level versus held abs-last-to-mean. Nearest |Spearman| 0.9912760705725899. Inversion range 0.025676664228237014 to 0.9356787201044813, inside 0.01 and 0.99.

Desk note: `internal/broker-quoted-spread-abs-first-to-mean-live-maxdiff-2026-12-13.md`.

This cloud screen is not the seal. Local desk seal follows.

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_abs_first_to_mean_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 0/6. Escalate full 24: false.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 11 | -0.4224 | 1.2825 | 0.000157 |
| EURUSD H1 Clear | 2 | -0.1991 | -0.8696 | -0.000107 |
| EURUSD H1 Both | 11 | -0.4224 | 0.6304 | 0.000077 |
| XAUUSD H1 Fail | 56 | -0.0707 | -0.0325 | -0.000049 |
| XAUUSD H1 Clear | 12 | 0.0548 | 0.4697 | 0.000220 |
| XAUUSD H1 Both | 57 | -0.1712 | -0.0325 | -0.000049 |

Status `THICK_EDGE_BQSAFTMHTF_PRESCREEN_FAIL`. Best positive OOS proxy `0.00021970867991894796` on `XAUUSD-BQSAFTMHTF-H1-BqsaftmClear-L24-M2-R48-TS48`, not admitted. Near 0.61%/day: false.

Cloud screen SHA: `6fa3e1a7c86a98c899d7ff6b9c4ee3fbb40f81f4`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_abs_first_to_mean_htf_2026_12_12/`

## Stack

Opened from accepted #1250 head `6a74f49059b23ab41dfe926389edb9bb0b4ae31d`. Git base `cursor/broker-quoted-spread-last-to-max-htf-3a4a`. Not stacked on held #1246, held #1223, or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal

## Local screen

Local desk seal on DESKTOP-PKSLKH3. Cloud PRESCREEN_FAIL 0/6 is not the seal. Cloud screen SHA `6fa3e1a7c86a98c899d7ff6b9c4ee3fbb40f81f4`.
Identity, near-constant, geometry, neighbor, Spearman rescale, desk inversion, locked H4 look=12, and live H1 maxdiff were rechecked on handed head `520ca3edc0d9387f26d86b614130256091e1402a` before the screen. Geometry assert GEOM_OK. Strategy calls `compute_bqsaftm_z_level(bars, look)`. Live series matches the written rebuild, maxdiff 0, at min_children=8 and at screen min_children=4. Inside the look window, the level is the absolute difference between the first resampled broker spread and the mean of the finite spreads in that same window. The first spread is the spread at the first bar of the look window, `window[0]`. The level stays in broker-spread points. A window is dropped when that first spread is not finite, or when fewer than 4 finite spreads remain. Floor 1.833333333333334. LOOK_H1=24. LOOK_H4=12. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

Local min_children=8 reprint matched the wait-note identity figures. EURUSD H1 bars 8342. EURUSD n=8318, median 1.833333333333334, std 12.347715851336213, IQR 1.083333333333334, near-median 0.03594614089925463. XAUUSD H1 bars 8332. XAUUSD n=8308, median 0.0, std 28.51739784717145, IQR 3.3333333333333144, near-median 0.5454983148772268. Nearly constant did not fire. H4 look=12 finite EURUSD 2148, XAUUSD 2243. H4 rebuild maxdiff 0. H4 module maxdiff 0.

Named wait-note raw reprints matched. EURUSD sealed last-to-max 371.29166666666663, sealed first-to-mean 174.66666666666666, held abs-last-to-mean 168.66666666666669, sealed window range 176.33333333333334, held low-time 178.29166666666666, sealed change-first-to-mean 160.33333333333334. XAUUSD sealed last-to-max 2831.75, sealed first-to-mean 258.66666666666663, held abs-last-to-mean 1325.5, sealed window range 1385.75, held low-time 1384.75, sealed change-first-to-mean 1260.0108695652175.

Local screen H1 resample min_children=4. Seed 1223, 20000 pairs. EURUSD H1 bars 8344. EURUSD n=8320, median 1.833333333333334, std 12.350325176793941, IQR 1.083333333333334, near-median 0.0359375. XAUUSD H1 bars 8341. XAUUSD n=8317, median 0.0, std 44.4360106943667, IQR 3.3333333333333144, near-median 0.5456294336900325. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160. Nearly constant did not fire.

Accepted rematch figures rematched before the screen. Smallest overlap maxdiff 21.492042824074073. Highest |Spearman| 0.9912760705725899. Inversion range 0.025676664228237014 to 0.9356787201044813.

Hold if live maxdiff is 0 versus a sealed or held series, or if |Spearman| ≥0.995, or if a defined pair inversion with any usable pair is ≤0.01 or ≥0.99, or a nearly constant level, or neighbor mean abs below 0.20. REPRINT_COUNT 0. IDENTITY_HOLD False. GEOMETRY_HOLD False. RESCALE_COUNT 0. NEIGHBOR_COUNT 0. LIVE_MAXDIFF_MEASURED True. SCREEN_OK True. HOLD False. Compared pair lines 768.
- Highest measured absolute Spearman is 0.9912760705725899, XAUUSD screen-resample rolling level versus sealed #1233 first-to-mean, inversion 0.034324942791762014, usable 16606. Absolute Spearman stayed below 0.995. Screen-resample best raw Spearman is 0.889127835915987 EURUSD versus sealed window range and 0.9833001772835558 XAUUSD versus held abs-last-to-mean. Screen-resample best rolling-level Spearman is 0.8047598002677883 EURUSD versus sealed first-to-mean and 0.9912760705725899 XAUUSD versus sealed first-to-mean.
- Highest measured defined inversion is 0.9356787201044813, XAUUSD screen-resample raw versus sealed #1247 change-threequarter-to-max, usable 12251. Lowest measured defined inversion is 0.025676664228237014, XAUUSD screen-resample raw versus held abs-last-to-mean, usable 13670. A finite inversion with any usable pair stayed defined. Defined pair inversion stayed inside 0.01 and 0.99.
- Min_children=8 nearest raw mean abs is tick-volume MAD ratio on EURUSD at 3.493398783398229 and held abs-last-to-mean on XAUUSD at 4.800302920879474. Both stay at or above 0.20.
- Screen resample min_children=4 nearest raw mean abs is tick-volume MAD ratio on EURUSD at 3.492545173816621 and held abs-last-to-mean on XAUUSD at 5.458648951945813. Both stay at or above 0.20.
- Smallest finite overlap maxdiff remains 21.492042824074073, EURUSD rolling level versus held abs-last-to-mean. That figure is not 0. Wait-note rolling level rematched the same figure, n=8272, disagree 7463. Screen-resample rolling level rematched the same figure, n=8274, disagree 7419. Raw EURUSD versus held abs-last-to-mean overlap maxdiff stayed 168.66666666666669. Smallest wait-note and screen-resample raw overlap maxdiff stayed 160.33333333333334 versus sealed change-first-to-mean.

The monotonic rescale hold did not fire. The cloud screen is not the desk seal.

Local prescreen hits **0/6**. EURUSD H1 Fail n_is=11 e_is=-0.42239669421487275; Clear n_is=2 e_is=-0.19912574203991318; Both n_is=11 e_is=-0.42239669421487275. XAUUSD H1 Fail n_is=56 e_is=-0.07074301512686303; Clear n_is=12 e_is=0.0547872034006092; Both n_is=57 e_is=-0.17121321917697313. No cell had n_is>=50 and e_is>0. The full 24 stayed closed. Pass 0/6 of the declared prescreen. Declared family 24. The local cell counts matched the cloud figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status: `THICK_EDGE_BQSAFTMHTF_PRESCREEN_FAIL` **0/6**. Best positive OOS proxy is 0.00021970867991894796, about 0.0220%/day, on `XAUUSD-BQSAFTMHTF-H1-BqsaftmClear-L24-M2-R48-TS48`, n_is=12, e_is=0.0547872034006092, e_oos=0.46970359106283427, not admitted, below 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. Local log `research/evidence/_bqsaftm_seal_run.log`. Local recheck log `research/evidence/_bqsaftm_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_broker_quoted_spread_abs_first_to_mean_htf_2026_12_12/`. Local screen finished 2026-12-13 06:31 HKT.

Runner next family, not opened: `none-broker-quoted-spread-abs-first-to-mean-opened-this-tip`. LOOK_H4 stayed 12.
Cloud screen commit `6fa3e1a7c86a98c899d7ff6b9c4ee3fbb40f81f4`. The following commit records the local seal SHA. The screen commit is not moved.
Local seal commit `ac9c81ba81844b5a5d5488992a2f76bd3494d924`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal.
Do not reseal #1250, #1249, #1248, or #1247. Do not reseal held #1246. Held #1219, held #1223, held #1246, and held abs-last-to-mean were not stacked as unique commits. Abs-last-to-mean stays held and closed. #1250 was not resealed.
