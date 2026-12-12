# Broker quoted-spread abs-quarter-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-abs-quarter-to-mean-htf`

## Frozen definition

Inside the look window, the level is the absolute gap from the first-quarter broker spread to the window mean of the finite spreads. The quarter index is `window.size // 4`. A window is dropped when the quarter spread is not finite, or when fewer than 4 finite spreads remain. The level stays in broker-spread points. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqsaqtm_z|>=1.50` and `level>=BQSAQTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `1.833333333333334`. Modes are `BqsaqtmFail`, `BqsaqtmClear`, `BqsaqtmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | 1.833333333333334 | 11.844177895875031 | 1.083333333333334 | 0.03606636210627555 |
| XAUUSD | 8308 | 0.0 | 27.617220245335584 | 3.3333333333333144 | 0.5456186807896004 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243. Neighbor wait-note nearest compared mean abs: EURUSD 3.391671259456277 tick-volume MAD ratio, XAUUSD 4.7394540271992085 sealed mean-abs-change. Screen nearest EURUSD 3.39083256698164 tick-volume MAD ratio, XAUUSD 5.365799575864347 sealed mean-abs-change.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **11.131944444444445**, not 0. That overlap is EURUSD rolling level versus sealed #1253 abs-mid-to-mean. Nearest |Spearman| 0.9942646200014962. Desk lowest defined inversion 0.023124171986029146, usable 16606. Standing inversion on that pair rematched 0.023125564588979224, usable 16605. Lowest defined raw inversion 0.029574996348765883. Highest defined inversion 0.9349991834068268. Inversion stayed inside 0.01 and 0.99. USABLE_1_OR_2 0.

Desk note: `internal/broker-quoted-spread-abs-quarter-to-mean-live-maxdiff-2026-12-13.md`.

This cloud screen is not the seal. Local desk seal follows.

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_abs_quarter_to_mean_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 0/6. Escalate full 24: false.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 8 | -0.7850000000000127 | 1.0383713355049 | 0.0001272015927798431 |
| EURUSD H1 Clear | 3 | -0.6471794871794883 | -0.9028571428570816 | -0.000055300480038885476 |
| EURUSD H1 Both | 8 | -0.7850000000000175 | 0.4685714285714591 | 0.00005740049826821787 |
| XAUUSD H1 Fail | 46 | -0.3625136724029782 | -0.3677280830190503 | -0.0004730236182411691 |
| XAUUSD H1 Clear | 15 | -0.5942016160851347 | 0.9032674885830788 | 0.0003168844851939987 |
| XAUUSD H1 Both | 47 | -0.5427068965019178 | -0.23136444665541356 | -0.00029761351591860895 |

Status `THICK_EDGE_BQSAQTMHTF_PRESCREEN_FAIL`. Best positive OOS proxy `0.0003168844851939987` on `XAUUSD-BQSAQTMHTF-H1-BqsaqtmClear-L24-M2-R48-TS48`, not admitted. Near 0.61%/day: false.

Cloud screen SHA: `4474525eacf24c96c2ed4833f9bfc906a7810a79`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_abs_quarter_to_mean_htf_2026_12_12/`

## Stack

Opened from accepted #1253 head `1502ebf536c9a4a42885f709fcef047641841d19`. Git base `cursor/broker-quoted-spread-abs-mid-to-mean-htf-3a4a`. Not stacked on held #1246, held #1223, or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal

## Local screen

Local desk seal on DESKTOP-PKSLKH3. Cloud PRESCREEN_FAIL 0/6 is not the seal. Cloud screen SHA `4474525eacf24c96c2ed4833f9bfc906a7810a79`.
Identity, geometry, neighbor, and the accepted desk maxdiff figures were rechecked on handed head `90eb45e90489517ecc141e80bded9d0748025b77` before the screen. Geometry assert GEOM_OK. Strategy calls `compute_bqsaqtm_z_level`. Live series matches the written rebuild, maxdiff 0, at min_children=8 and at screen min_children=4. Inside the look window, the level is the absolute gap from the first-quarter broker spread to the window mean of the finite spreads. The quarter index is `window.size // 4`. The level stays in broker-spread points. A window is dropped when the quarter spread is not finite, or when fewer than 4 finite spreads remain. Floor 1.833333333333334. LOOK_H1=24. LOOK_H4=12. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

Local min_children=8 reprint matched the wait-note identity figures. EURUSD H1 bars 8342. EURUSD n=8318, median 1.833333333333334, std 11.844177895875031, IQR 1.083333333333334, near-median 0.03606636210627555. XAUUSD H1 bars 8332. XAUUSD n=8308, median 0.0, std 27.617220245335584, IQR 3.3333333333333144, near-median 0.5456186807896004. Nearly constant did not fire. H4 look=12 finite EURUSD 2148, XAUUSD 2243. H4 rebuild maxdiff 0. H4 module maxdiff 0.

Local screen H1 resample min_children=4. Seed 1223, 20000 pairs. EURUSD H1 bars 8344. EURUSD n=8320, median 1.833333333333334, std 11.847092387908582, IQR 1.083333333333334, near-median 0.036057692307692304. XAUUSD H1 bars 8341. XAUUSD n=8317, median 0.0, std 43.70752260206473, IQR 3.3333333333333144, near-median 0.5457496693519298. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160. Nearly constant did not fire.

Accepted rematch figures rematched before the screen. Smallest finite overlap maxdiff 11.131944444444445. Highest absolute Spearman 0.9942646200014962. Desk lowest defined inversion 0.023124171986029146, usable 16606. Standing inversion on that pair rematched 0.023125564588979224, usable 16605. Lowest defined raw inversion 0.029574996348765883. Highest defined inversion 0.9349991834068268. USABLE_1_OR_2 0. Rebuild maxdiff 0. Desk live maxdiff note stayed sha256 `1ffca5c0b7e31f85e8d5208462c7a87a03b26c0906702426097f4252ce37fa4a`, size 28162.

Hold if live maxdiff is 0 versus a sealed or held series, or if |Spearman| >=0.995, or if a defined pair inversion with any usable pair is <=0.01 or >=0.99, or a nearly constant level, or neighbor mean abs below 0.20. HOLD False.
- Highest measured absolute Spearman is 0.9942646200014962, screen-resample XAUUSD rolling level versus sealed #1253 abs-mid-to-mean. Absolute Spearman stayed below 0.995.
- Highest measured defined inversion is 0.9349991834068268, screen-resample XAUUSD raw versus sealed change-threequarter-to-max. Desk lowest defined inversion is 0.023124171986029146, usable 16606, screen-resample XAUUSD rolling level versus sealed #1253 abs-mid-to-mean. Lowest defined raw inversion is 0.029574996348765883, wait-note XAUUSD raw versus sealed abs-mid-to-mean. Defined pair inversion stayed inside 0.01 and 0.99. USABLE_1_OR_2 0.
- Min_children=8 nearest raw mean abs is tick-volume MAD ratio on EURUSD at 3.391671259456277 and sealed mean-abs-change on XAUUSD at 4.7394540271992085. Both stay at or above 0.20.
- Screen resample min_children=4 nearest raw mean abs is tick-volume MAD ratio on EURUSD at 3.39083256698164 and sealed mean-abs-change on XAUUSD at 5.365799575864347. Both stay at or above 0.20.
- Smallest finite overlap maxdiff remains 11.131944444444445, EURUSD rolling level versus sealed #1253 abs-mid-to-mean. That figure is not 0.

The monotonic rescale hold did not fire. The cloud screen is not the desk seal.

Local prescreen hits **0/6**. EURUSD H1 Fail n_is=8 e_is=-0.7850000000000127; Clear n_is=3 e_is=-0.6471794871794883; Both n_is=8 e_is=-0.7850000000000175. XAUUSD H1 Fail n_is=46 e_is=-0.3625136724029782; Clear n_is=15 e_is=-0.5942016160851347; Both n_is=47 e_is=-0.5427068965019178. Escalate gate is n_is>=50 and e_is>0. No cell cleared that gate. The full 24 did not run. The local cell counts matched the cloud figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status: `THICK_EDGE_BQSAQTMHTF_PRESCREEN_FAIL` **0/6**. Declared 24. Best positive OOS proxy is 0.0003168844851939987, about 0.0317%/day, on `XAUUSD-BQSAQTMHTF-H1-BqsaqtmClear-L24-M2-R48-TS48`, n_is=15, e_is=-0.5942016160851347, e_oos=0.9032674885830788, not admitted, below 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_bqsaqtm_seal_run.log`. Local recheck log `research/evidence/_bqsaqtm_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_broker_quoted_spread_abs_quarter_to_mean_htf_2026_12_12/`. Local screen finished 2026-12-13 07:54 HKT.

Runner next family, not opened: `none-broker-quoted-spread-abs-quarter-to-mean-opened-this-tip`. LOOK_H4 stayed 12.
Cloud screen commit `4474525eacf24c96c2ed4833f9bfc906a7810a79`. The following commit records the local seal SHA. The screen commit is not moved.
Local seal commit `a413f47a0d669308ffd0043690d2baa16b892428`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal.
Do not reseal #1253, #1252, or #1251. Do not reseal held #1246. Held #1219, held #1223, and held #1246 were not stacked as unique commits.
