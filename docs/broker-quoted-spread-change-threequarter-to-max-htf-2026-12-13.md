# Broker quoted-spread change-threequarter-to-max HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-change-threequarter-to-max-htf`

## Frozen definition

Inside the look window, the change series is the absolute first difference of the resampled broker spread. The level is the third-quarter absolute change in that window minus the max of the finite absolute changes in the same window. The third-quarter index is `(3 * diffs.size) // 4`. The level stays in broker-spread points. A window is dropped when the third-quarter absolute change is not finite, or when fewer than 4 finite absolute changes remain. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqsctqtx_z|>=1.50` and `level>=BQSCTQTX_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `-40.0`. Modes are `BqsctqtxFail`, `BqsctqtxClear`, `BqsctqtxBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | -40.0 | 30.646645978191035 | 20.0 | 0.33782159172878096 |
| XAUUSD | 8308 | 0.0 | 102.3449363091368 | 28.0 | 0.587385652383245 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **34.86631944444445**, not 0. That overlap is EURUSD rolling level versus sealed #1228 window range. Desk largest |Spearman| 0.9614624110439434, nearest defined inversion 0.9751522132631233, usable 12154.

This cloud screen is not the seal. Local desk seal follows.

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_change_threequarter_to_max_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 1/6. Escalate full 24: true.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 127 | -0.1106 | -0.2967 | -0.001290 |
| EURUSD H1 Clear | 59 | 0.1409 | -0.1580 | -0.000261 |
| EURUSD H1 Both | 131 | -0.0950 | -0.3211 | -0.001416 |
| XAUUSD H1 Fail | 25 | 0.3116 | -0.0146 | -0.000060 |
| XAUUSD H1 Clear | 13 | 0.1043 | 0.5868 | 0.000377 |
| XAUUSD H1 Both | 25 | 0.0305 | -0.0714 | -0.000297 |

Status `THICK_EDGE_BQSCTQTXHTF_ZERO_FAMILY_EXHAUSTED`. IS-stable pass 0/24. Best positive OOS proxy `0.0003774235490083752` on `XAUUSD-BQSCTQTXHTF-H1-BqsctqtxClear-L24-M2-R48-TS48`, about 0.0377%/day, not admitted. Near 0.61%/day: false.

Cloud screen SHA: `c820e41dd72fc5fb0f65e8f2736ac1f42044d644`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_change_threequarter_to_max_htf_2026_12_12/`

## Stack

Opened from accepted #1245 head `4a348bc59ac0bc64fe43184629aff135f2753fa5`. Git base `cursor/broker-quoted-spread-change-quarter-to-mean-htf-3a4a`. Not stacked on #1242, held #1223, held #1219, held #1246, or held change-threequarter-to-mean.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal

## Local screen

Local desk seal on DESKTOP-PKSLKH3. Cloud ZERO_FAMILY_EXHAUSTED 0/24 is not the seal. Cloud screen SHA `c820e41dd72fc5fb0f65e8f2736ac1f42044d644`.
Identity, near-constant, geometry, neighbor, Spearman rescale, desk inversion, locked H4 look=12, and live H1 maxdiff were rechecked on handed head `67db34da66415f2d961492e732920c75c65e7fae` before the screen. Geometry assert GEOM_OK. Strategy calls `compute_bqsctqtx_z_level(bars, look)`. Live series matches the written rebuild, maxdiff 0, at min_children=8 and at screen min_children=4. Inside the look window, the change series is the absolute first difference of the resampled broker spread. The level is the third-quarter absolute change in that window minus the max of the finite absolute changes in that same window. The third-quarter index is `(3 * diffs.size) // 4`. The level stays in broker-spread points. A window is dropped when the third-quarter absolute change is not finite, or when fewer than 4 finite absolute changes remain. Floor -40.0. LOOK_H1=24. LOOK_H4=12. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

Local min_children=8 reprint matched the wait-note identity figures. EURUSD H1 bars 8342. EURUSD n=8318, median -40.0, std 30.646645978191035, IQR 20.0, near-median 0.33782159172878096. XAUUSD H1 bars 8332. XAUUSD n=8308, median 0.0, std 102.3449363091368, IQR 28.0, near-median 0.587385652383245. Nearly constant did not fire. H4 look=12 finite EURUSD 2148, XAUUSD 2243. H4 rebuild maxdiff 0.

Named wait-note raw reprints matched. EURUSD held change-threequarter-to-mean 178.69565217391303, sealed #1244 threequarter-to-mean 257.3333333333333, sealed #1245 change-quarter-to-mean 368.95652173913044, sealed #1239 change mid-to-mean 367.2173913043478, sealed #1237 change first-to-mean 370.695652173913, sealed #1235 change last-to-mean 367.304347826087, sealed #1228 window range 384.0. XAUUSD held change-threequarter-to-mean 1383.1304347826087, sealed #1244 threequarter-to-mean 1385.75, sealed #1245 change-quarter-to-mean 2766.2608695652175, sealed #1239 change mid-to-mean 2766.2608695652175, sealed #1237 change first-to-mean 2829.130434782609, sealed #1235 change last-to-mean 2829.130434782609, sealed #1228 window range 2892.0.

Local screen H1 resample min_children=4. Seed 1223, 20000 pairs. EURUSD H1 bars 8344. EURUSD n=8320, median -40.0, std 30.546120746478525, IQR 20.0, near-median 0.3403846153846154. XAUUSD H1 bars 8341. XAUUSD n=8317, median 0.0, std 189.82997768376515, IQR 28.0, near-median 0.5874714440302994. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160. Nearly constant did not fire.

Hold if live maxdiff is 0 versus a sealed or held series, or if |Spearman| ≥0.995, or if a defined pair inversion with any usable pair is ≤0.01 or ≥0.99, or a nearly constant level, or neighbor mean abs below 0.20. REPRINT_COUNT 0. IDENTITY_HOLD False. GEOMETRY_HOLD False. RESCALE_COUNT 0. NEIGHBOR_COUNT 0. LIVE_MAXDIFF_MEASURED True. SCREEN_OK True. HOLD False.
- Highest measured absolute Spearman is 0.9614624110439434, XAUUSD screen-resample rolling level versus sealed #1235 change last-to-mean, inversion 0.07408970340004822, usable 16588. Absolute Spearman stayed below 0.995. Wait-note rolling-level XAUUSD Spearman versus sealed change last-to-mean rematched 0.960007.
- Highest measured defined inversion is 0.9751522132631233, XAUUSD screen-resample raw versus sealed #1228 window range, usable 12154. Lowest measured defined inversion is 0.05573157851978227, XAUUSD screen-resample raw versus held change-threequarter-to-mean, usable 12309. A finite inversion with any usable pair stayed defined. Defined pair inversion stayed inside 0.01 and 0.99.
- Min_children=8 nearest raw mean abs is held change-threequarter-to-mean on EURUSD at 49.34979666934986 and on XAUUSD at 40.70799229658161. Both stay at or above 0.20.
- Screen resample min_children=4 nearest raw mean abs is held change-threequarter-to-mean on EURUSD at 49.44897052675584 and on XAUUSD at 48.29794397018156. Both stay at or above 0.20.
- Smallest finite overlap maxdiff remains 34.86631944444445, EURUSD rolling level versus sealed #1228 window range. That figure is not 0. The accepted wait-note rematch of that pair is 34.86631944444445, n=8272, disagree 8272, Spearman 0.914164, inversion 0.123523. Screen-resample rolling level rematched the same figure, n=8274, disagree 8274. Raw EURUSD versus sealed #1228 overlap maxdiff stayed 384.0. Smallest wait-note and screen-resample raw overlap maxdiff stayed 178.69565217391303 versus held change-threequarter-to-mean.

The monotonic rescale hold did not fire. The cloud screen is not the desk seal.

Local prescreen hits **1/6**. EURUSD H1 Fail n_is=127 e_is=-0.11057686791422969; Clear n_is=59 e_is=0.140878422479069; Both n_is=131 e_is=-0.0949779843132232. XAUUSD H1 Fail n_is=25 e_is=0.3116484095847427; Clear n_is=13 e_is=0.1042998890089242; Both n_is=25 e_is=0.030453735162770137. EURUSD Clear has n_is>=50 and e_is>0, so the full 24 opened. The local cell counts matched the cloud figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status: `THICK_EDGE_BQSCTQTXHTF_ZERO_FAMILY_EXHAUSTED` **0/24**. Declared 24. Best positive OOS proxy is 0.0003774235490083752, about 0.0377%/day, on `XAUUSD-BQSCTQTXHTF-H1-BqsctqtxClear-L24-M2-R48-TS48`, n_is=13, e_is=0.1042998890089242, e_oos=0.5868173715264057, not admitted, below 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_bqsctqtx_seal_run.log`. Local recheck log `research/evidence/_bqsctqtx_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_broker_quoted_spread_change_threequarter_to_max_htf_2026_12_12/`. Local screen finished 2026-12-13 04:57 HKT.

Runner next family, not opened: `none-broker-quoted-spread-change-threequarter-to-max-opened-this-tip`. LOOK_H4 stayed 12.
Cloud screen commit `c820e41dd72fc5fb0f65e8f2736ac1f42044d644`. The following commit records the local seal SHA. The screen commit is not moved.
Local seal commit `1853826f3de7c569d3d34483828f514fb0455f4a`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal.
Do not reseal #1245. Do not reseal held #1246. Held #1219, held #1223, held #1246, and held change-threequarter-to-mean were not stacked as unique commits. #1245 was not resealed.
