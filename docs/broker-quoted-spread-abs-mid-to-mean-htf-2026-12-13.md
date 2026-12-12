# Broker quoted-spread abs-mid-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-abs-mid-to-mean-htf`

## Frozen definition

Inside the look window, the level is the absolute gap from the mid broker spread to the window mean of the finite spreads. Mid is `window[window.size // 2]`. A window is dropped when the mid spread is not finite, or when fewer than 4 finite spreads remain. The level stays in broker-spread points. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqsamtm_z|>=1.50` and `level>=BQSAMTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `1.833333333333334`. Modes are `BqsamtmFail`, `BqsamtmClear`, `BqsamtmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | 1.833333333333334 | 11.62499281475029 | 1.083333333333334 | 0.03594614089925463 |
| XAUUSD | 8308 | 0.0 | 27.344333721600584 | 3.3333333333333144 | 0.5456186807896004 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243. Neighbor wait-note nearest compared mean abs: EURUSD 3.3478166952411836 tick-volume MAD ratio, XAUUSD 4.714675221368612 sealed mean-abs-change.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **15.243294585346215**, not 0. That overlap is EURUSD rolling level versus sealed #1237 change-first-to-mean. Nearest |Spearman| 0.9903908483018812. Inversion range 0.031746031746031744 to 0.9377756001959824, inside 0.01 and 0.99. USABLE_1_OR_2 0.

Desk note: `internal/broker-quoted-spread-abs-mid-to-mean-live-maxdiff-2026-12-13.md`.

This cloud screen is not the seal. Local desk seal follows.

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_abs_mid_to_mean_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 0/6. Escalate full 24: false.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 7 | -0.3029 | 0.0000 | 0.000000 |
| EURUSD H1 Clear | 3 | -0.1600 | 0.0000 | 0.000000 |
| EURUSD H1 Both | 7 | -0.7314 | 0.0000 | 0.000000 |
| XAUUSD H1 Fail | 45 | -0.0831 | -0.0640 | -0.000060 |
| XAUUSD H1 Clear | 15 | -0.2107 | 0.1779 | 0.000073 |
| XAUUSD H1 Both | 48 | -0.1809 | -0.0335 | -0.000031 |

Status `THICK_EDGE_BQSAMTMHTF_PRESCREEN_FAIL`. Best positive OOS proxy `7.279958623620409e-05` on `XAUUSD-BQSAMTMHTF-H1-BqsamtmClear-L24-M2-R48-TS48`, not admitted. Near 0.61%/day: false.

Cloud screen SHA: `e5e3a4d88324b1940c74f981311e659e6e5c1086`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_abs_mid_to_mean_htf_2026_12_12/`

## Stack

Opened from accepted #1252 head `1bfec1c92894a1822644c559730dbc8a19e1bcd0`. Git base `cursor/broker-quoted-spread-mean-abs-change-htf-3a4a`. Not stacked on held #1246, held #1223, or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal

## Local screen

Local desk seal on DESKTOP-PKSLKH3. Cloud PRESCREEN_FAIL 0/6 is not the seal. Cloud screen SHA `e5e3a4d88324b1940c74f981311e659e6e5c1086`.
Identity, geometry, neighbor, and the accepted desk maxdiff figures were rechecked on handed head `2a69148c6ecc7c2854081d36b193984db1ec325c` before the screen. Geometry assert GEOM_OK. Strategy calls `compute_bqsamtm_z_level`. Live series matches the written rebuild, maxdiff 0, at min_children=8 and at screen min_children=4. Inside the look window, the level is the absolute gap from the mid broker spread to the window mean of the finite spreads. Mid is `window[window.size // 2]`. The level stays in broker-spread points. A window is dropped when the mid spread is not finite, or when fewer than 4 finite spreads remain. Floor 1.833333333333334. LOOK_H1=24. LOOK_H4=12. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

Local min_children=8 reprint matched the wait-note identity figures. EURUSD H1 bars 8342. EURUSD n=8318, median 1.833333333333334, std 11.62499281475029, IQR 1.083333333333334, near-median 0.03594614089925463. XAUUSD H1 bars 8332. XAUUSD n=8308, median 0.0, std 27.344333721600584, IQR 3.3333333333333144, near-median 0.5456186807896004. Nearly constant did not fire. H4 look=12 finite EURUSD 2148, XAUUSD 2243. H4 rebuild maxdiff 0. H4 module maxdiff 0.

Local screen H1 resample min_children=4. Seed 1223, 20000 pairs. EURUSD H1 bars 8344. EURUSD n=8320, median 1.833333333333334, std 11.628049692693823, IQR 1.083333333333334, near-median 0.0359375. XAUUSD H1 bars 8341. XAUUSD n=8317, median 0.0, std 43.538076787420195, IQR 3.3333333333333144, near-median 0.5457496693519298. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160. Nearly constant did not fire.

Accepted rematch figures rematched before the screen. Smallest finite overlap maxdiff 15.243294585346215. Highest absolute Spearman 0.9903908483018812. Inversion range 0.031746031746031744 to 0.9377756001959824. USABLE_1_OR_2 0. Rebuild maxdiff 0.

Hold if live maxdiff is 0 versus a sealed or held series, or if |Spearman| >=0.995, or if a defined pair inversion with any usable pair is <=0.01 or >=0.99, or a nearly constant level, or neighbor mean abs below 0.20. HOLD False.
- Highest measured absolute Spearman is 0.9903908483018812, screen-resample XAUUSD rolling level versus sealed quarter-to-mean. Absolute Spearman stayed below 0.995.
- Highest measured defined inversion is 0.9377756001959824, screen-resample XAUUSD raw versus sealed change-threequarter-to-max. Lowest measured defined inversion is 0.031746031746031744, screen-resample XAUUSD raw versus held abs-last-to-mean. Defined pair inversion stayed inside 0.01 and 0.99. USABLE_1_OR_2 0.
- Min_children=8 nearest raw mean abs is tick-volume MAD ratio on EURUSD at 3.3478166952411836 and sealed mean-abs-change on XAUUSD at 4.714675221368612. Both stay at or above 0.20.
- Screen resample min_children=4 nearest raw mean abs is tick-volume MAD ratio on EURUSD at 3.347017528613789 and sealed mean-abs-change on XAUUSD at 5.33954202410638. Both stay at or above 0.20.
- Smallest finite overlap maxdiff remains 15.243294585346215, EURUSD rolling level versus sealed #1237 change-first-to-mean. That figure is not 0.

The monotonic rescale hold did not fire. The cloud screen is not the desk seal.

Local prescreen hits **0/6**. EURUSD H1 Fail n_is=7 e_is=-0.3028571428571481; Clear n_is=3 e_is=-0.16000000000000222; Both n_is=7 e_is=-0.7314285714285752. XAUUSD H1 Fail n_is=45 e_is=-0.08309583487149681; Clear n_is=15 e_is=-0.21073804811181215; Both n_is=48 e_is=-0.18094747415052756. Escalate gate is n_is>=50 and e_is>0. No cell cleared that gate. The full 24 did not run. The local cell counts matched the cloud figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status: `THICK_EDGE_BQSAMTMHTF_PRESCREEN_FAIL` **0/6**. Declared 24. Best positive OOS proxy is 7.279958623620409e-05, about 0.0073%/day, on `XAUUSD-BQSAMTMHTF-H1-BqsamtmClear-L24-M2-R48-TS48`, n_is=15, e_is=-0.21073804811181215, e_oos=0.17786787795885267, not admitted, below 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_bqsamtm_seal_run.log`. Local recheck log `research/evidence/_bqsamtm_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_broker_quoted_spread_abs_mid_to_mean_htf_2026_12_12/`. Local screen finished 2026-12-13 07:21 HKT.

Runner next family, not opened: `none-broker-quoted-spread-abs-mid-to-mean-opened-this-tip`. LOOK_H4 stayed 12.
Cloud screen commit `e5e3a4d88324b1940c74f981311e659e6e5c1086`. The following commit records the local seal SHA. The screen commit is not moved.
Local seal commit `2b599e1265e34e7b39d3edcf2b52d61d226c0de3`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal.
Do not reseal #1252 or #1251. Do not reseal held #1246. Held #1219, held #1223, and held #1246 were not stacked as unique commits.
