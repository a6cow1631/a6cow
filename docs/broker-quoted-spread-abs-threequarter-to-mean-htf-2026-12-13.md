# Broker quoted-spread abs-threequarter-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-abs-threequarter-to-mean-htf`

## Frozen definition

Inside the look window, the level is the absolute gap from the three-quarter broker spread to the window mean of the finite spreads. The three-quarter index is `(3 * window.size) // 4`. A window is dropped when the three-quarter spread is not finite, or when fewer than 4 finite spreads remain. The level stays in broker-spread points. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqsatqtm_z|>=1.50` and `level>=BQSATQTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `1.833333333333334`. Modes are `BqsatqtmFail`, `BqsatqtmClear`, `BqsatqtmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | 1.833333333333334 | 11.884654162055483 | 1.083333333333334 | 0.03594614089925463 |
| XAUUSD | 8308 | 0.0 | 27.725464707523898 | 3.3333333333333144 | 0.545739046701974 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243. Neighbor wait-note nearest compared mean abs: EURUSD 3.4198019587645327 tick-volume MAD ratio, XAUUSD 4.888006060162024 sealed mean-abs-change. Screen nearest EURUSD 3.419110506816462 tick-volume MAD ratio, XAUUSD 5.513573996337169 sealed mean-abs-change.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **9.144675925925931**, not 0. That overlap is EURUSD rolling level versus sealed #1254 abs-quarter-to-mean. Highest wait-note |Spearman| 0.9936090000490616. Note highest |Spearman| 0.9939513348833737 is the screen figure and stays below 0.995. Lowest wait-note defined inversion 0.024858553027567114. Note lowest defined inversion 0.02414789834999398, usable 16606. Standing inversion on that pair rematched 0.02408912978018669, usable 16605. Lowest defined raw inversion 0.0310122878876536. Highest defined inversion 0.9289126853377265. Inversion stayed inside 0.01 and 0.99. USABLE_1_OR_2 0.

Desk note: `internal/broker-quoted-spread-abs-threequarter-to-mean-live-maxdiff-2026-12-13.md`.

This cloud screen is not the seal. Do not ask the desk to seal yet.

## Stack

Opened from accepted #1254 head `60ad149b510ad801de8cc308eabd805fe794fc8e`. Git base `cursor/broker-quoted-spread-abs-quarter-to-mean-htf-3a4a`. Not stacked on held #1246, held #1223, or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_abs_threequarter_to_mean_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 0/6. Escalate full 24: false.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 5 | -0.5600000000000261 | 0.0 | 0.0 |
| EURUSD H1 Clear | 2 | 1.839999999999978 | 0.0 | 0.0 |
| EURUSD H1 Both | 6 | 0.33999999999997604 | 0.0 | 0.0 |
| XAUUSD H1 Fail | 50 | -0.1646266281282682 | -0.10130143121657742 | -0.00011846196276747722 |
| XAUUSD H1 Clear | 17 | 0.08978088226606168 | 0.3980944180357331 | 0.00018621275360450074 |
| XAUUSD H1 Both | 52 | -0.11383769829206228 | 0.17174398911396876 | 0.00021087941492636085 |

Status `THICK_EDGE_BQSATQTMHTF_PRESCREEN_FAIL`. Best positive OOS proxy `0.00021087941492636085` on `XAUUSD-BQSATQTMHTF-H1-BqsatqtmBoth-L24-M2-R48-TS48`, not admitted. Near 0.61%/day: false.

Cloud screen SHA: `33d5bdf1cc28a4bb9c1278fd6e99afb5015f9371`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_abs_threequarter_to_mean_htf_2026_12_12/`

## Local screen

Local desk seal on DESKTOP-PKSLKH3. Cloud PRESCREEN_FAIL 0/6 is not the seal. Cloud screen SHA `33d5bdf1cc28a4bb9c1278fd6e99afb5015f9371`.
Identity, geometry, neighbor, and the accepted desk maxdiff figures were rechecked on handed head `91347b075d519d34e754582967d474c073be35aa` before the screen. Geometry assert GEOM_OK. Strategy calls `compute_bqsatqtm_z_level`. Live series matches the written rebuild, maxdiff 0, at min_children=8 and at screen min_children=4. Inside the look window, the level is the absolute gap from the three-quarter broker spread to the window mean of the finite spreads. The three-quarter index is `(3 * window.size) // 4`. The level stays in broker-spread points. A window is dropped when the three-quarter spread is not finite, or when fewer than 4 finite spreads remain. Floor 1.833333333333334. LOOK_H1=24. LOOK_H4=12. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

Local min_children=8 reprint matched the wait-note identity figures. EURUSD H1 bars 8342. EURUSD n=8318, median 1.833333333333334, std 11.884654162055483, IQR 1.083333333333334, near-median 0.03594614089925463. XAUUSD H1 bars 8332. XAUUSD n=8308, median 0.0, std 27.725464707523898, IQR 3.3333333333333144, near-median 0.545739046701974. Nearly constant did not fire. H4 look=12 finite EURUSD 2148, XAUUSD 2243. H4 rebuild maxdiff 0. H4 module maxdiff 0.

Local screen H1 resample min_children=4. Seed 1223, 20000 pairs. EURUSD H1 bars 8344. EURUSD n=8320, median 1.833333333333334, std 11.88753215674436, IQR 1.083333333333334, near-median 0.0359375. XAUUSD H1 bars 8341. XAUUSD n=8317, median 0.0, std 43.77379299070275, IQR 3.3333333333333144, near-median 0.5458699050138272. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160. Nearly constant did not fire.

Accepted rematch figures rematched before the screen. Smallest finite overlap maxdiff 9.144675925925931. Highest absolute Spearman 0.9939513348833737. Desk lowest defined inversion 0.02414789834999398, usable 16606. Standing inversion on that pair rematched 0.02408912978018669, usable 16605. Lowest defined raw inversion 0.0310122878876536. Highest defined inversion 0.9289126853377265. USABLE_1_OR_2 0. Rebuild maxdiff 0. Desk live maxdiff note stayed sha256 `537a7e267c0187dee9c3ee7d98dff2894a145487c3ac0d7149d12fabfe888ba3`, size 31460.

Hold if live maxdiff is 0 versus a sealed or held series, or if |Spearman| >=0.995, or if a defined pair inversion with any usable pair is <=0.01 or >=0.99, or a nearly constant level, or neighbor mean abs below 0.20. HOLD False.
- Highest measured absolute Spearman is 0.9939513348833737, screen-resample XAUUSD rolling level versus sealed #1253 abs-mid-to-mean. Absolute Spearman stayed below 0.995.
- Highest measured defined inversion is 0.9289126853377265, wait-note XAUUSD raw versus sealed last-to-max. Desk lowest defined inversion is 0.02414789834999398, usable 16606, screen-resample XAUUSD rolling level versus sealed #1253 abs-mid-to-mean. Lowest defined raw inversion is 0.0310122878876536, screen-resample XAUUSD raw versus held abs-last-to-mean. Defined pair inversion stayed inside 0.01 and 0.99. USABLE_1_OR_2 0.
- Min_children=8 nearest raw mean abs is tick-volume MAD ratio on EURUSD at 3.4198019587645327 and sealed mean-abs-change on XAUUSD at 4.888006060162024. Both stay at or above 0.20.
- Screen resample min_children=4 nearest raw mean abs is tick-volume MAD ratio on EURUSD at 3.419110506816462 and sealed mean-abs-change on XAUUSD at 5.513573996337169. Both stay at or above 0.20.
- Smallest finite overlap maxdiff remains 9.144675925925931, EURUSD rolling level versus sealed #1254 abs-quarter-to-mean. That figure is not 0.

The monotonic rescale hold did not fire. The cloud screen is not the desk seal.

Local prescreen hits **0/6**. EURUSD H1 Fail n_is=5 e_is=-0.5600000000000261; Clear n_is=2 e_is=1.839999999999978; Both n_is=6 e_is=0.33999999999997604. XAUUSD H1 Fail n_is=50 e_is=-0.1646266281282682; Clear n_is=17 e_is=0.08978088226606168; Both n_is=52 e_is=-0.11383769829206228. Escalate gate is n_is>=50 and e_is>0. No cell cleared that gate. The full 24 did not run. The local cell counts matched the cloud figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status: `THICK_EDGE_BQSATQTMHTF_PRESCREEN_FAIL` **0/6**. Declared 24. Best positive OOS proxy is 0.00021087941492636085, about 0.0211%/day, on `XAUUSD-BQSATQTMHTF-H1-BqsatqtmBoth-L24-M2-R48-TS48`, n_is=52, e_is=-0.11383769829206228, e_oos=0.17174398911396876, not admitted, below 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_bqsatqtm_seal_run.log`. Local recheck log `research/evidence/_bqsatqtm_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_broker_quoted_spread_abs_threequarter_to_mean_htf_2026_12_12/`. Local screen finished 2026-12-13 08:20 HKT.

Runner next family, not opened: `none-broker-quoted-spread-abs-threequarter-to-mean-opened-this-tip`. LOOK_H4 stayed 12.
Cloud screen commit `33d5bdf1cc28a4bb9c1278fd6e99afb5015f9371`. The following commit records the local seal SHA. The screen commit is not moved.
Local seal commit `a0b0c5435a2481c1c60b5d5b4eb5288274e18976`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal.
Do not reseal #1254, #1253, #1252, or #1251. Do not reseal held #1246. Held #1219, held #1223, and held #1246 were not stacked as unique commits.
