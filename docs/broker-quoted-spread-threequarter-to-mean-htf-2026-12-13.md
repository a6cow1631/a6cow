# Broker quoted-spread threequarter-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-threequarter-to-mean-htf`

## Frozen definition

Inside the look window, the level is the third-quarter resampled broker spread of that window minus the mean of the finite spreads in that same window. The third-quarter index is `(3 * window.size) // 4`. The level stays in broker-spread points. A window is dropped when the third-quarter spread is not finite, or when fewer than 4 finite spreads remain. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqstqtm_z|>=1.50` and `level>=BQSTQTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `-1.75`. Modes are `BqstqtmFail`, `BqstqtmClear`, `BqstqtmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | -1.75 | 12.753274231944028 | 0.875 | 0.02224092329886992 |
| XAUUSD | 8308 | 0.0 | 28.503992916773466 | 1.6666666666666572 | 0.545739046701974 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **15.432870370370374**, not 0. That overlap is EURUSD rolling level versus sealed #1243 quarter-to-mean.

This cloud screen is not the seal. Local desk seal follows.

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_threequarter_to_mean_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 0/6. Escalate full 24: false.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 6 | -0.6600 | 1.8400 | 0.000113 |
| EURUSD H1 Clear | 2 | 1.8400 | 1.8400 | 0.000113 |
| EURUSD H1 Both | 6 | -0.1600 | 1.8400 | 0.000113 |
| XAUUSD H1 Fail | 28 | -0.0409 | -0.0677 | -0.000115 |
| XAUUSD H1 Clear | 6 | 0.4505 | 0.0478 | 0.000025 |
| XAUUSD H1 Both | 28 | -0.0409 | -0.2004 | -0.000352 |

Status `THICK_EDGE_BQSTQTMHTF_PRESCREEN_FAIL`. Best positive OOS proxy `0.00011270097830710532` on `EURUSD-BQSTQTMHTF-H1-BqstqtmFail-L24-M2-R48-TS48`, not admitted. Near 0.61%/day: false.

Cloud screen SHA: `baec85b44d0f5825b78cbcc19507622f31ff89ea`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_threequarter_to_mean_htf_2026_12_12/`

## Stack

Opened from accepted #1243 head `d29ba4fc91655e18ae73867c1f76c88c758dd2b3`. Git base `cursor/broker-quoted-spread-quarter-to-mean-htf-3a4a`. Not stacked on #1242, held #1223, or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal

## Local screen

Local desk seal on DESKTOP-PKSLKH3. Cloud PRESCREEN_FAIL 0/6 is not the seal. Cloud screen SHA `baec85b44d0f5825b78cbcc19507622f31ff89ea`.
Identity, near-constant, geometry, neighbor, Spearman rescale, desk inversion, locked H4 look=12, and live H1 maxdiff were rechecked on handed head `3ae1cd3882316d1daa289a3b6886a6372a4a95ce` before the screen. Geometry assert GEOM_OK. Strategy calls `compute_bqstqtm_z_level(bars, look)`. Live series matches the written rebuild, maxdiff 0, at min_children=8 and at screen min_children=4. Inside the look window, the level is the third-quarter resampled broker spread of that window minus the mean of the finite spreads in that same window. The third-quarter index is `(3 * window.size) // 4`. The level stays in broker-spread points. A window is dropped when the third-quarter spread is not finite, or when fewer than 4 finite spreads remain. Floor -1.75. LOOK_H1=24. LOOK_H4=12. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

Local min_children=8 reprint matched the wait-note identity figures. EURUSD H1 bars 8342. EURUSD n=8318, median -1.75, std 12.753274231944028, IQR 0.875, near-median 0.02224092329886992. XAUUSD H1 bars 8332. XAUUSD n=8308, median 0.0, std 28.503992916773466, IQR 1.6666666666666572, near-median 0.545739046701974. Nearly constant did not fire. H4 look=12 finite EURUSD 2148, XAUUSD 2243. H4 rebuild maxdiff 0.

Named wait-note raw reprints matched. EURUSD sealed #1243 quarter-to-mean 192.0, sealed #1241 mid-to-mean 184.0, sealed #1239 change mid-to-mean 242.92572463768113, sealed #1237 change first-to-mean 192.33333333333334, sealed #1235 change last-to-mean 192.33333333333334, sealed #1233 first-to-mean 192.0, sealed #1231 last-to-mean 192.0, sealed #1228 window range 281.7083333333333, sealed #1225 change-time 175.52898550724638. XAUUSD sealed #1243 quarter-to-mean 1446.0, sealed #1241 mid-to-mean 1446.0, sealed #1239 change mid-to-mean 1511.4891304347825, sealed #1237 change first-to-mean 1511.4891304347825, sealed #1235 change last-to-mean 1511.4891304347825, sealed #1233 first-to-mean 1446.0, sealed #1231 last-to-mean 1446.0, sealed #1228 window range 1506.25, sealed #1225 change-time 1384.945652173913.

Local screen H1 resample min_children=4. Seed 1223, 20000 pairs. EURUSD H1 bars 8344. EURUSD n=8320, median -1.75, std 12.758984302013976, IQR 0.875, near-median 0.022235576923076924. XAUUSD H1 bars 8341. XAUUSD n=8317, median 0.0, std 44.37424883430866, IQR 1.6666666666666572, near-median 0.5458699050138272. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160. Nearly constant did not fire.

Hold if live maxdiff is 0 versus a sealed or held series, or if |Spearman| ≥0.995, or if pair inversion ≤0.01 or ≥0.99, or a nearly constant level, or neighbor mean abs below 0.20. REPRINT_COUNT 0. IDENTITY_HOLD False. GEOMETRY_HOLD False. RESCALE_COUNT 0. NEIGHBOR_COUNT 0. LIVE_MAXDIFF_MEASURED True. SCREEN_OK True. HOLD False.
- Highest measured absolute Spearman is 0.994301, XAUUSD screen-resample rolling level versus sealed #1241 mid-to-mean, inversion 0.025406, usable 16610. Absolute Spearman stayed below 0.995. Wait-note rolling-level XAUUSD Spearman versus sealed mid-to-mean rematched 0.994007, inversion 0.025754, usable 16619.
- Highest measured inversion is 0.933459, EURUSD screen-resample raw versus sealed #1228 window range. Lowest measured inversion is 0.025406, the same XAUUSD screen-resample rolling level pair, usable 16610. Pair inversion stayed inside 0.01 and 0.99.
- Min_children=8 nearest raw mean abs is sealed #1221 third-smallest-step location on EURUSD at 4.701829805996473 and on XAUUSD at 6.69122722529898. Wait-note raw mean abs versus sealed tick-volume abs-change stay-run rematched 4.710657147880249 EURUSD and 6.712345981693824 XAUUSD. All stay at or above 0.20.
- Screen resample min_children=4 nearest raw mean abs is sealed #1221 on EURUSD at 4.710156688306483 and held median-step on XAUUSD at 7.3508218079775505. Both stay at or above 0.20.
- Smallest finite overlap maxdiff remains 15.432870370370374, EURUSD rolling level versus sealed #1243 quarter-to-mean. That figure is not 0. The accepted wait-note rematch of that pair is 15.432870370370374, n=8272, disagree 7781, Spearman 0.799305, inversion 0.188565. Screen-resample rolling level rematched the same figure, n=8274, disagree 7767. Raw EURUSD versus sealed #1243 overlap maxdiff stayed 192.0. Smallest wait-note and screen-resample raw overlap maxdiff stayed 174.82464235949774 versus sealed iqr-ratio. Sealed #1242 overlap maxdiff was not 0.

The monotonic rescale hold did not fire. The cloud screen is not the desk seal.

Local prescreen hits **0/6**. EURUSD H1 Fail n_is=6 e_is=-0.6600000000000119; Clear n_is=2 e_is=1.8400000000000272; Both n_is=6 e_is=-0.1600000000000071. XAUUSD H1 Fail n_is=28 e_is=-0.04088924394243708; Clear n_is=6 e_is=0.4504537351627673; Both n_is=28 e_is=-0.04088924394243708. The full 24 did not open. The local cell counts matched the cloud figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status: `THICK_EDGE_BQSTQTMHTF_PRESCREEN_FAIL` **0/6**. Declared 24. Best positive OOS proxy is 0.00011270097830710532, about 0.0113%/day, on `EURUSD-BQSTQTMHTF-H1-BqstqtmFail-L24-M2-R48-TS48`, n_is=6, e_is=-0.6600000000000119, e_oos=1.8400000000000323, not admitted, below 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_bqstqtm_seal_run.log`. Local recheck log `research/evidence/_bqstqtm_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_broker_quoted_spread_threequarter_to_mean_htf_2026_12_12/`. Local screen finished 2026-12-13 04:08 HKT.

Runner next family, not opened: `none-broker-quoted-spread-threequarter-to-mean-opened-this-tip`. LOOK_H4 stayed 12.
Cloud screen commit `baec85b44d0f5825b78cbcc19507622f31ff89ea`. The following commit records the local seal SHA. The screen commit is not moved.
Local seal commit `79686e51f28678a1539dbc5f18892d76db0581fa`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal.
Do not reseal #1243 or #1241. Held #1223, held #1219, and #1242 were not ancestors. #1242 was not resealed.
