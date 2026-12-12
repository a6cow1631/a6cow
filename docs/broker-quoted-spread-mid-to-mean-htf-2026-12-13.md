# Broker quoted-spread mid-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-mid-to-mean-htf`

## Frozen definition

Inside the look window, the level is the middle resampled broker spread of that window minus the mean of the finite spreads in that same window. The middle index is `window.size // 2`. The level stays in broker-spread points. A window is dropped when the middle spread is not finite, or when fewer than 4 finite spreads remain. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqsmtm_z|>=1.50` and `level>=BQSMTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `-1.75`. Modes are `BqsmtmFail`, `BqsmtmClear`, `BqsmtmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | -1.75 | 12.485303293084904 | 0.875 | 0.02224092329886992 |
| XAUUSD | 8308 | 0.0 | 28.08259876227557 | 1.6666666666666572 | 0.5456186807896004 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **30.989315997383255**, not 0. That overlap is EURUSD rolling level versus sealed #1239 change mid-to-mean.

This cloud screen is not the seal. Local desk seal follows.

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_mid_to_mean_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 0/6. Escalate full 24: false.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 5 | 0.0400 | 0.0000 | 0.000000 |
| EURUSD H1 Clear | 3 | -0.1600 | 0.0000 | 0.000000 |
| EURUSD H1 Both | 5 | 0.0400 | 0.0000 | 0.000000 |
| XAUUSD H1 Fail | 23 | 0.3992 | 0.0020 | 0.000003 |
| XAUUSD H1 Clear | 4 | -1.0495 | 0.0755 | 0.000035 |
| XAUUSD H1 Both | 23 | 0.3992 | 0.0020 | 0.000003 |

Status `THICK_EDGE_BQSMTMHTF_PRESCREEN_FAIL`. Best positive OOS proxy `3.5294259748056185e-05` on `XAUUSD-BQSMTMHTF-H1-BqsmtmClear-L24-M2-R48-TS48`, not admitted. Near 0.61%/day: false.

Cloud screen SHA: `9d5dcb439e9405ba1fee671f342f1d097702df19`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_mid_to_mean_htf_2026_12_12/`

## Stack

Opened from accepted #1239 head `f0584d1be2fbf9fab88212707e49ab9f2d3ca7a6`. Git base `cursor/broker-quoted-spread-change-mid-to-mean-htf-3a4a`. Not stacked on #1240, held #1223, or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal

## Local screen

Local desk seal on DESKTOP-PKSLKH3. Cloud PRESCREEN_FAIL 0/6 is not the seal. Cloud screen SHA `9d5dcb439e9405ba1fee671f342f1d097702df19`.
Identity, near-constant, geometry, neighbor, Spearman rescale, desk inversion, locked H4 look=12, and live H1 maxdiff were rechecked on handed head `a600f4ffe2abe97b9d4add9efdb255a12a8ca906` before the screen. Geometry assert GEOM_OK. Strategy calls `compute_bqsmtm_z_level(bars, look)`. Live series matches the written rebuild, maxdiff 0, at min_children=8 and at screen min_children=4. Inside the look window, the level is the middle resampled broker spread of that window minus the mean of the finite spreads in that same window. The middle index is `window.size // 2`. The level stays in broker-spread points. A window is dropped when the middle spread is not finite, or when fewer than 4 finite spreads remain. Floor -1.75. LOOK_H1=24. LOOK_H4=12. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

Local min_children=8 reprint matched the wait-note identity figures. EURUSD H1 bars 8342. EURUSD n=8318, median -1.75, std 12.485303293084904, IQR 0.875, near-median 0.02224092329886992. XAUUSD H1 bars 8332. XAUUSD n=8308, median 0.0, std 28.08259876227557, IQR 1.6666666666666572, near-median 0.5456186807896004. Nearly constant did not fire. H4 look=12 finite EURUSD 2148, XAUUSD 2243. H4 rebuild maxdiff 0.

Named wait-note raw reprints matched. EURUSD sealed #1239 change mid-to-mean 250.92572463768113, sealed #1237 change first-to-mean 192.33333333333334, sealed #1235 change last-to-mean 192.33333333333334, sealed #1233 first-to-mean 192.0, sealed #1231 last-to-mean 192.0, sealed #1228 window range 267.7083333333333, sealed #1225 change-time 175.78985507246378. XAUUSD sealed #1239 change mid-to-mean 1380.5108695652175, sealed #1237 change first-to-mean 1511.4891304347825, sealed #1235 change last-to-mean 1511.4891304347825, sealed #1233 first-to-mean 1446.0, sealed #1231 last-to-mean 1446.0, sealed #1228 window range 1506.25, sealed #1225 change-time 1385.2065217391305.

Local screen H1 resample min_children=4. Seed 1223, 20000 pairs. EURUSD H1 bars 8344. EURUSD n=8320, median -1.75, std 12.491200868956586, IQR 0.875, near-median 0.022235576923076924. XAUUSD H1 bars 8341. XAUUSD n=8317, median 0.0, std 44.106129864047176, IQR 1.6666666666666572, near-median 0.5457496693519298. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160. Nearly constant did not fire.

Hold if live maxdiff is 0 versus a sealed or held series, or if |Spearman| ≥0.995, or if pair inversion ≤0.01 or ≥0.99, or a nearly constant level, or neighbor mean abs below 0.20. REPRINT_COUNT 0. IDENTITY_HOLD False. GEOMETRY_HOLD False. RESCALE_COUNT 0. NEIGHBOR_COUNT 0. LIVE_MAXDIFF_MEASURED True. SCREEN_OK True. HOLD False.
- Highest measured absolute Spearman is 0.992920, XAUUSD screen-resample rolling level versus sealed #1239 change mid-to-mean, inversion 0.027746, usable 16615. Absolute Spearman stayed below 0.995. Wait-note rolling-level XAUUSD Spearman versus sealed change mid-to-mean rematched 0.992758, inversion 0.029237, usable 16623.
- Highest measured inversion is 0.934153, EURUSD wait-note raw versus sealed #1228 window range. Lowest measured inversion is 0.027746, the same XAUUSD screen-resample rolling level pair, usable 16615. Pair inversion stayed inside 0.01 and 0.99.
- Min_children=8 nearest raw mean abs is sealed #1239 change mid-to-mean on EURUSD at 4.435932986259935 and sealed #1226 on XAUUSD at 6.467754233887149. Both stay at or above 0.20.
- Screen resample min_children=4 nearest raw mean abs is sealed #1239 change mid-to-mean on EURUSD at 4.444307849080268 and sealed #1226 on XAUUSD at 7.12730006013229. Both stay at or above 0.20.
- Smallest finite overlap maxdiff remains 30.989315997383255, EURUSD rolling level versus sealed #1239 change mid-to-mean. That figure is not 0. The accepted wait-note rematch of that pair is 30.989315997383255. Screen-resample rolling level rematched the same figure, n=8274, disagree 8274. Wait-note pair n=8272, disagree 8272, Spearman 0.957742, inversion 0.044144. Raw EURUSD versus sealed #1239 overlap maxdiff stayed 250.92572463768113. Smallest wait-note and screen-resample raw overlap maxdiff stayed 175.01891716001856 versus sealed iqr-ratio.

The monotonic rescale hold did not fire. The cloud screen is not the desk seal.

Local prescreen hits **0/6**. EURUSD H1 Fail n_is=5 e_is=0.040000000000010694; Clear n_is=3 e_is=-0.1600000000000136; Both n_is=5 e_is=0.039999999999995595. XAUUSD H1 Fail n_is=23 e_is=0.399229329399548; Clear n_is=4 e_is=-1.049546264837234; Both n_is=23 e_is=0.399229329399548. The full 24 did not open. The local cell counts matched the cloud figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status: `THICK_EDGE_BQSMTMHTF_PRESCREEN_FAIL` **0/6**. Declared 24. Best positive OOS proxy is 3.5294259748056185e-05, about 0.0035%/day, on `XAUUSD-BQSMTMHTF-H1-BqsmtmClear-L24-M2-R48-TS48`, n_is=4, e_is=-1.049546264837234, e_oos=0.07545373516277151, not admitted, below 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_bqsmtm_seal_run.log`. Local recheck log `research/evidence/_bqsmtm_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_broker_quoted_spread_mid_to_mean_htf_2026_12_12/`. Local screen finished 2026-12-13 03:27 HKT.

Runner next family, not opened: `none-broker-quoted-spread-mid-to-mean-opened-this-tip`. LOOK_H4 stayed 12.
Cloud screen commit `9d5dcb439e9405ba1fee671f342f1d097702df19`. The following commit records the local seal SHA. The screen commit is not moved.
Local seal commit `0373414dbcba89936953f27e459fc77398bfc95f`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal.
Do not merge #1239 or #1240.
Do not reseal #1239, #1240, or #1238. Held #1223 and held #1219 were not sealed.
