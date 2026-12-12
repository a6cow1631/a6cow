# Broker quoted-spread change-quarter-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-change-quarter-to-mean-htf`

## Frozen definition

Inside the look window, the change series is the absolute first difference of the resampled broker spread. The level is the first-quarter absolute change in that window minus the mean of the finite absolute changes in the same window. The first-quarter index is `diffs.size // 4`. The level stays in broker-spread points. A window is dropped when the first-quarter absolute change is not finite, or when fewer than 4 finite absolute changes remain. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqscqtm_z|>=1.50` and `level>=BQSCQTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `-3.4782608695652173`. Modes are `BqscqtmFail`, `BqscqtmClear`, `BqscqtmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | -3.4782608695652173 | 16.573409317723247 | 1.4782608695652173 | 0.30247655686463093 |
| XAUUSD | 8308 | 0.0 | 32.45336675382786 | 3.4782608695652173 | 0.5451372171401059 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **12.121754227053136**, not 0. That overlap is EURUSD rolling level versus sealed #1239 change mid-to-mean. Desk largest |Spearman| 0.994985, nearest inversion 0.022451.

This cloud screen is not the seal. Local desk seal follows.

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_change_quarter_to_mean_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 2/6. Escalate full 24: true.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 221 | -0.1101 | -0.2496 | -0.001697 |
| EURUSD H1 Clear | 28 | -0.2883 | -0.2088 | -0.000269 |
| EURUSD H1 Both | 221 | -0.1101 | -0.2496 | -0.001697 |
| XAUUSD H1 Fail | 79 | 0.1711 | -0.0224 | -0.000100 |
| XAUUSD H1 Clear | 13 | -0.4319 | 0.5846 | 0.000239 |
| XAUUSD H1 Both | 81 | 0.2091 | 0.0138 | 0.000062 |

Status `THICK_EDGE_BQSCQTMHTF_ZERO_FAMILY_EXHAUSTED`. IS-stable pass 0/24. Best positive OOS proxy `0.0004271219844239182` on `XAGUSD-BQSCQTMHTF-H1-BqscqtmFail-L24-M2-R48-TS48`, about 0.0427%/day, not admitted. Near 0.61%/day: false.

Cloud screen SHA: `20be68551e767646fb461adc52cacad93ab0b0ef`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_change_quarter_to_mean_htf_2026_12_12/`

## Stack

Opened from accepted #1244 head `607993e4abe1fad6dee6ed3a22398c836e469d89`. Git base `cursor/broker-quoted-spread-threequarter-to-mean-htf-3a4a`. Not stacked on #1242, held #1223, or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal

## Local screen

Local desk seal on DESKTOP-PKSLKH3. Cloud ZERO_FAMILY_EXHAUSTED 0/24 is not the seal. Cloud screen SHA `20be68551e767646fb461adc52cacad93ab0b0ef`.
Identity, near-constant, geometry, neighbor, Spearman rescale, desk inversion, locked H4 look=12, and live H1 maxdiff were rechecked on handed head `146204ad929322c5f2a4866e9dde403a3661294c` before the screen. Geometry assert GEOM_OK. Strategy calls `compute_bqscqtm_z_level(bars, look)`. Live series matches the written rebuild, maxdiff 0, at min_children=8 and at screen min_children=4. Inside the look window, the change series is the absolute first difference of the resampled broker spread. The level is the first-quarter absolute change in that window minus the mean of the finite absolute changes in that same window. The first-quarter index is `diffs.size // 4`. The level stays in broker-spread points. A window is dropped when the first-quarter absolute change is not finite, or when fewer than 4 finite absolute changes remain. Floor -3.4782608695652173. LOOK_H1=24. LOOK_H4=12. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

Local min_children=8 reprint matched the wait-note identity figures. EURUSD H1 bars 8342. EURUSD n=8318, median -3.4782608695652173, std 16.573409317723247, IQR 1.4782608695652173, near-median 0.30247655686463093. XAUUSD H1 bars 8332. XAUUSD n=8308, median 0.0, std 32.45336675382786, IQR 3.4782608695652173, near-median 0.5451372171401059. Nearly constant did not fire. H4 look=12 finite EURUSD 2148, XAUUSD 2243. H4 rebuild maxdiff 0.

Named wait-note raw reprints matched. EURUSD sealed #1244 threequarter-to-mean 221.33152173913044, sealed #1243 quarter-to-mean 221.33152173913044, sealed #1241 mid-to-mean 213.33152173913044, sealed #1239 change mid-to-mean 192.0, sealed #1237 change first-to-mean 192.0, sealed #1235 change last-to-mean 192.0, sealed #1233 first-to-mean 184.59601449275362, sealed #1231 last-to-mean 221.33152173913044, sealed #1228 window range 209.43478260869566. XAUUSD sealed #1244 threequarter-to-mean 1511.4891304347825, sealed #1243 quarter-to-mean 1380.5108695652175, sealed #1241 mid-to-mean 1511.4891304347825, sealed #1239 change mid-to-mean 1446.0, sealed #1237 change first-to-mean 1446.0, sealed #1235 change last-to-mean 1446.0, sealed #1233 first-to-mean 1448.6195652173913, sealed #1231 last-to-mean 1448.6195652173913, sealed #1228 window range 1571.7391304347825.

Local screen H1 resample min_children=4. Seed 1223, 20000 pairs. EURUSD H1 bars 8344. EURUSD n=8320, median -3.4782608695652173, std 16.58205092345806, IQR 1.4782608695652173, near-median 0.30480769230769234. XAUUSD H1 bars 8341. XAUUSD n=8317, median 0.0, std 56.031080524703036, IQR 3.4782608695652173, near-median 0.5452687267043405. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160. Nearly constant did not fire.

Hold if live maxdiff is 0 versus a sealed or held series, or if |Spearman| ≥0.995, or if pair inversion ≤0.01 or ≥0.99, or a nearly constant level, or neighbor mean abs below 0.20. REPRINT_COUNT 0. IDENTITY_HOLD False. GEOMETRY_HOLD False. RESCALE_COUNT 0. NEIGHBOR_COUNT 0. LIVE_MAXDIFF_MEASURED True. SCREEN_OK True. HOLD False.
- Highest measured absolute Spearman is 0.994985, XAUUSD screen-resample rolling level versus sealed #1239 change mid-to-mean, inversion 0.022451, usable 16614. Absolute Spearman stayed below 0.995. Wait-note rolling-level XAUUSD Spearman versus sealed change mid-to-mean rematched 0.994674, inversion 0.023464, usable 16621.
- Highest measured inversion is 0.860844, EURUSD wait-note raw versus sealed #1228 window range. Lowest measured inversion is 0.022451, the same XAUUSD screen-resample rolling level pair, usable 16614. Pair inversion stayed inside 0.01 and 0.99.
- Min_children=8 nearest raw mean abs is sealed #1243 quarter-to-mean on EURUSD at 4.487375466510554 and on XAUUSD at 6.719938177276312. Both stay at or above 0.20.
- Screen resample min_children=4 nearest raw mean abs is sealed #1243 quarter-to-mean on EURUSD at 4.495737963350056 and on XAUUSD at 7.340808854920863. Both stay at or above 0.20.
- Smallest finite overlap maxdiff remains 12.121754227053136, EURUSD rolling level versus sealed #1239 change mid-to-mean. That figure is not 0. The accepted wait-note rematch of that pair is 12.121754227053136, n=8272, disagree 7088, Spearman 0.922671, inversion 0.099803. Screen-resample rolling level rematched the same figure, n=8274, disagree 7042, Spearman 0.921875, inversion 0.098366. Raw EURUSD versus sealed #1239 overlap maxdiff stayed 192.0. Smallest wait-note and screen-resample raw overlap maxdiff stayed 172.5356477887836 versus sealed min-ratio. Sealed #1242 overlap maxdiff was not 0.

The monotonic rescale hold did not fire. The cloud screen is not the desk seal.

Local prescreen hits **2/6**. EURUSD H1 Fail n_is=221 e_is=-0.11010705006600212; Clear n_is=28 e_is=-0.28829146984512943; Both n_is=221 e_is=-0.11010705006600212. XAUUSD H1 Fail n_is=79 e_is=0.1710690818962884; Clear n_is=13 e_is=-0.4319476802479591; Both n_is=81 e_is=0.20914858802641756. XAUUSD Fail and Both have n_is>=50 and e_is>0, so the full 24 opened. The local cell counts matched the cloud figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status: `THICK_EDGE_BQSCQTMHTF_ZERO_FAMILY_EXHAUSTED` **0/24**. Declared 24. Best positive OOS proxy is 0.0004271219844239182, about 0.0427%/day, on `XAGUSD-BQSCQTMHTF-H1-BqscqtmFail-L24-M2-R48-TS48`, n_is=152, e_is=-0.03184726641426217, e_oos=0.609588100686497, not admitted, below 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_bqscqtm_seal_run.log`. Local recheck log `research/evidence/_bqscqtm_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_broker_quoted_spread_change_quarter_to_mean_htf_2026_12_12/`. Local screen finished 2026-12-13 04:23 HKT.

Runner next family, not opened: `none-broker-quoted-spread-change-quarter-to-mean-opened-this-tip`. LOOK_H4 stayed 12.
Cloud screen commit `20be68551e767646fb461adc52cacad93ab0b0ef`. The following commit records the local seal SHA. The screen commit is not moved.
Local seal commit `97692cc4c41ecb2a4ee2cf4c21480968293f77d1`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal.
Do not reseal #1244. Held #1223, held #1219, and #1242 were not ancestors. #1242 was not resealed.
