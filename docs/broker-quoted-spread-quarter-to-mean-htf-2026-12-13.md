# Broker quoted-spread quarter-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-quarter-to-mean-htf`

## Frozen definition

Inside the look window, the level is the first-quarter resampled broker spread of that window minus the mean of the finite spreads in that same window. The quarter index is `window.size // 4`. The level stays in broker-spread points. A window is dropped when the quarter spread is not finite, or when fewer than 4 finite spreads remain. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqsqtm_z|>=1.50` and `level>=BQSQTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `-1.75`. Modes are `BqsqtmFail`, `BqsqtmClear`, `BqsqtmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | -1.75 | 12.706841566215791 | 0.875 | 0.02236114450589084 |
| XAUUSD | 8308 | 0.0 | 28.390171594844745 | 1.6666666666666572 | 0.5456186807896004 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **19.290798611111114**, not 0. That overlap is EURUSD rolling level versus sealed #1241 mid-to-mean.

This cloud screen is not the seal. Local desk seal follows.

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_quarter_to_mean_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 0/6. Escalate full 24: false.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 6 | -0.3077 | 0.0000 | 0.000000 |
| EURUSD H1 Clear | 3 | -0.1600 | 0.0000 | 0.000000 |
| EURUSD H1 Both | 6 | -0.3077 | 0.0000 | 0.000000 |
| XAUUSD H1 Fail | 24 | -0.1061 | 0.0208 | 0.000045 |
| XAUUSD H1 Clear | 4 | -1.0495 | -0.0287 | -0.000017 |
| XAUUSD H1 Both | 24 | -0.1061 | 0.1018 | 0.000220 |

Status `THICK_EDGE_BQSQTMHTF_PRESCREEN_FAIL`. Best positive OOS proxy `0.0002203041083240004` on `XAUUSD-BQSQTMHTF-H1-BqsqtmBoth-L24-M2-R48-TS48`, not admitted. Near 0.61%/day: false.

Cloud screen SHA: `b431da335053af473b9882e27ed643ce34902723`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_quarter_to_mean_htf_2026_12_12/`

## Stack

Opened from accepted #1241 head `be59cbe65af4e27fb558ab0569af1d3319a2f24b`. Git base `cursor/broker-quoted-spread-mid-to-mean-htf-3a4a`. Not stacked on #1242, held #1223, or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal

## Local screen

Local desk seal on DESKTOP-PKSLKH3. Cloud PRESCREEN_FAIL 0/6 is not the seal. Cloud screen SHA `b431da335053af473b9882e27ed643ce34902723`.
Identity, near-constant, geometry, neighbor, Spearman rescale, desk inversion, locked H4 look=12, and live H1 maxdiff were rechecked on handed head `a9042faffd6a475770be1bba4c45ecc95601f989` before the screen. Geometry assert GEOM_OK. Strategy calls `compute_bqsqtm_z_level(bars, look)`. Live series matches the written rebuild, maxdiff 0, at min_children=8 and at screen min_children=4. Inside the look window, the level is the first-quarter resampled broker spread of that window minus the mean of the finite spreads in that same window. The quarter index is `window.size // 4`. The level stays in broker-spread points. A window is dropped when the quarter spread is not finite, or when fewer than 4 finite spreads remain. Floor -1.75. LOOK_H1=24. LOOK_H4=12. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

Local min_children=8 reprint matched the wait-note identity figures. EURUSD H1 bars 8342. EURUSD n=8318, median -1.75, std 12.706841566215791, IQR 0.875, near-median 0.02236114450589084. XAUUSD H1 bars 8332. XAUUSD n=8308, median 0.0, std 28.390171594844745, IQR 1.6666666666666572, near-median 0.5456186807896004. Nearly constant did not fire. H4 look=12 finite EURUSD 2148, XAUUSD 2243. H4 rebuild maxdiff 0.

Named wait-note raw reprints matched. EURUSD sealed #1241 mid-to-mean 184.0, sealed #1239 change mid-to-mean 192.33333333333334, sealed #1237 change first-to-mean 192.33333333333334, sealed #1235 change last-to-mean 261.9710144927536, sealed #1233 first-to-mean 184.0, sealed #1231 last-to-mean 192.0, sealed #1228 window range 278.6666666666667, sealed #1225 change-time 176.05072463768116. XAUUSD sealed #1241 mid-to-mean 1446.0, sealed #1239 change mid-to-mean 1511.4891304347825, sealed #1237 change first-to-mean 1511.4891304347825, sealed #1235 change last-to-mean 1511.4891304347825, sealed #1233 first-to-mean 1446.0, sealed #1231 last-to-mean 1446.0, sealed #1228 window range 1506.25, sealed #1225 change-time 1385.4673913043478.

Local screen H1 resample min_children=4. Seed 1223, 20000 pairs. EURUSD H1 bars 8344. EURUSD n=8320, median -1.75, std 12.712583824168115, IQR 0.875, near-median 0.02235576923076923. XAUUSD H1 bars 8341. XAUUSD n=8317, median 0.0, std 44.30296476464836, IQR 1.6666666666666572, near-median 0.5457496693519298. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160. Nearly constant did not fire.

Hold if live maxdiff is 0 versus a sealed or held series, or if |Spearman| ≥0.995, or if pair inversion ≤0.01 or ≥0.99, or a nearly constant level, or neighbor mean abs below 0.20. REPRINT_COUNT 0. IDENTITY_HOLD False. GEOMETRY_HOLD False. RESCALE_COUNT 0. NEIGHBOR_COUNT 0. LIVE_MAXDIFF_MEASURED True. SCREEN_OK True. HOLD False.
- Highest measured absolute Spearman is 0.993998, XAUUSD screen-resample rolling level versus sealed #1241 mid-to-mean, inversion 0.026184, usable 16613. Absolute Spearman stayed below 0.995. Wait-note rolling-level XAUUSD Spearman versus sealed mid-to-mean rematched 0.993724, inversion 0.027556, usable 16621.
- Highest measured inversion is 0.933624, EURUSD screen-resample raw versus sealed #1228 window range. Lowest measured inversion is 0.026184, the same XAUUSD screen-resample rolling level pair, usable 16613. Pair inversion stayed inside 0.01 and 0.99.
- Min_children=8 nearest raw mean abs is sealed #1226 fifth-smallest-step location on EURUSD at 4.678280824114157 and on XAUUSD at 6.653433261096396. Wait-note raw mean abs versus sealed tick-volume abs-change stay-run rematched 4.6830149939722725 EURUSD and 6.6750534349225505 XAUUSD. All stay at or above 0.20.
- Screen resample min_children=4 nearest raw mean abs is sealed #1221 on EURUSD at 4.686613368598221 and sealed #1226 on XAUUSD at 7.313419522950491. Both stay at or above 0.20.
- Smallest finite overlap maxdiff remains 19.290798611111114, EURUSD rolling level versus sealed #1241 mid-to-mean. That figure is not 0. The accepted wait-note rematch of that pair is 19.290798611111114, n=8272, disagree 7534, Spearman 0.916123, inversion 0.106579. Screen-resample rolling level rematched the same figure, n=8274, disagree 7512. Raw EURUSD versus sealed #1241 overlap maxdiff stayed 184.0. Smallest wait-note and screen-resample raw overlap maxdiff stayed 174.99154709195585 versus sealed iqr-ratio. Sealed #1242 overlap maxdiff was not 0.

The monotonic rescale hold did not fire. The cloud screen is not the desk seal.

Local prescreen hits **0/6**. EURUSD H1 Fail n_is=6 e_is=-0.30772727272726946; Clear n_is=3 e_is=-0.16000000000001804; Both n_is=6 e_is=-0.30772727272727574. XAUUSD H1 Fail n_is=24 e_is=-0.10610560492218248; Clear n_is=4 e_is=-1.049546264837227; Both n_is=24 e_is=-0.10610560492218248. The full 24 did not open. The local cell counts matched the cloud figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status: `THICK_EDGE_BQSQTMHTF_PRESCREEN_FAIL` **0/6**. Declared 24. Best positive OOS proxy is 0.0002203041083240004, about 0.0220%/day, on `XAUUSD-BQSQTMHTF-H1-BqsqtmBoth-L24-M2-R48-TS48`, n_is=24, e_is=-0.10610560492218248, e_oos=0.101832762383699, not admitted, below 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_bqsqtm_seal_run.log`. Local recheck log `research/evidence/_bqsqtm_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_broker_quoted_spread_quarter_to_mean_htf_2026_12_12/`. Local screen finished 2026-12-13 03:50 HKT.

Runner next family, not opened: `none-broker-quoted-spread-quarter-to-mean-opened-this-tip`. LOOK_H4 stayed 12.
Cloud screen commit `b431da335053af473b9882e27ed643ce34902723`. The following commit records the local seal SHA. The screen commit is not moved.
Local seal commit `eafe0b4108c6cbbee0c02072bca36d1a02eafcdd`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal.
Do not reseal #1241. Held #1223, held #1219, and #1242 were not ancestors. #1242 was not resealed.
