# Broker quoted-spread quarter-to-max HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-quarter-to-max-htf`

## Frozen definition

Inside the look window, the level is the first-quarter resampled broker spread minus the max of the finite spreads in that same window. The quarter index is `window.size // 4`. The level stays in broker-spread points. A window is dropped when the quarter spread is not finite, or when fewer than 4 finite spreads remain. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqsqtmx_z|>=1.50` and `level>=BQSQTMX_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `-42.0`. Modes are `BqsqtmxFail`, `BqsqtmxClear`, `BqsqtmxBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | -42.0 | 29.265780491151332 | 20.0 | 0.022120702091849003 |
| XAUUSD | 8308 | 0.0 | 106.8058399927748 | 80.0 | 0.608690418873375 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **19.711805555555557**, not 0. That overlap is EURUSD rolling level versus sealed #1248 first-to-max. Nearest |Spearman| 0.9942607335650446. Inversion range 0.015784680764949915 to 0.9800766283524904. Identity, geometry, and neighbor cleared.

Desk note: `internal/broker-quoted-spread-quarter-to-max-live-maxdiff-2026-12-13.md`.

This cloud screen is not the seal. Local desk seal follows.

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_quarter_to_max_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 0/6. Escalate full 24: false.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 83 | -0.1102 | -0.5631 | -0.001828 |
| EURUSD H1 Clear | 28 | 0.4483 | -0.3380 | -0.000331 |
| EURUSD H1 Both | 87 | -0.0395 | -0.7022 | -0.002409 |
| XAUUSD H1 Fail | 16 | -0.0668 | -0.2168 | -0.000697 |
| XAUUSD H1 Clear | 7 | -0.1924 | 0.2487 | 0.000116 |
| XAUUSD H1 Both | 17 | 0.0093 | -0.1781 | -0.000583 |

Status `THICK_EDGE_BQSQTMXHTF_PRESCREEN_FAIL`. Best positive OOS proxy `0.00011633366586837262` on `XAUUSD-BQSQTMXHTF-H1-BqsqtmxClear-L24-M2-R48-TS48`, not admitted. Near 0.61%/day: false.

Cloud screen SHA: `6cd9b268773bf40ab7107b46c17f9683b40aec7e`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_quarter_to_max_htf_2026_12_12/`

## Stack

Opened from accepted #1248 head `ab9f86c1914218d05cd7ce0741ab3887eadf9d1b`. Git base `cursor/broker-quoted-spread-first-to-max-htf-3a4a`. Not stacked on held #1246, held #1223, or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal

## Local screen

Local desk seal on DESKTOP-PKSLKH3. Cloud PRESCREEN_FAIL 0/6 is not the seal. Cloud screen SHA `6cd9b268773bf40ab7107b46c17f9683b40aec7e`.
Identity, near-constant, geometry, neighbor, Spearman rescale, desk inversion, locked H4 look=12, and live H1 maxdiff were rechecked on handed head `2ebf662160526c22b94b9d6ddd923aa521857c6d` before the screen. Geometry assert GEOM_OK. Strategy calls `compute_bqsqtmx_z_level(bars, look)`. Live series matches the written rebuild, maxdiff 0, at min_children=8 and at screen min_children=4. Inside the look window, the level is the first-quarter resampled broker spread minus the max of the finite spreads in that same window. The quarter index is `window.size // 4`. The level stays in broker-spread points. A window is dropped when the quarter spread is not finite, or when fewer than 4 finite spreads remain. Floor -42.0. LOOK_H1=24. LOOK_H4=12. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

Local min_children=8 reprint matched the wait-note identity figures. EURUSD H1 bars 8342. EURUSD n=8318, median -42.0, std 29.265780491151332, IQR 20.0, near-median 0.022120702091849003. XAUUSD H1 bars 8332. XAUUSD n=8308, median 0.0, std 106.8058399927748, IQR 80.0, near-median 0.608690418873375. Nearly constant did not fire. H4 look=12 finite EURUSD 2148, XAUUSD 2243. H4 rebuild maxdiff 0.

Named wait-note raw reprints matched. EURUSD sealed #1248 first-to-max 184.0, sealed #1243 quarter-to-mean 179.29166666666666, sealed #1247 change-threequarter-to-max 192.0, held change-threequarter-to-mean 352.0, sealed #1228 window range 384.0. XAUUSD sealed #1248 first-to-max 1446.0, sealed #1243 quarter-to-mean 1385.75, sealed #1247 change-threequarter-to-max 1446.0, held change-threequarter-to-mean 2766.2608695652175, sealed #1228 window range 2892.0.

Local screen H1 resample min_children=4. Seed 1223, 20000 pairs. EURUSD H1 bars 8344. EURUSD n=8320, median -42.0, std 29.148121685894893, IQR 20.0, near-median 0.022115384615384617. XAUUSD H1 bars 8341. XAUUSD n=8317, median 0.0, std 195.47012195361796, IQR 80.0, near-median 0.6087531561861248. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160. Nearly constant did not fire.

Accepted rematch figures rematched before the screen. Smallest overlap maxdiff 19.711805555555557. Nearest |Spearman| 0.9942607335650446. Inversion range 0.015784680764949915 to 0.9800766283524904.

Hold if live maxdiff is 0 versus a sealed or held series, or if |Spearman| ≥0.995, or if a defined pair inversion with any usable pair is ≤0.01 or ≥0.99, or a nearly constant level, or neighbor mean abs below 0.20. REPRINT_COUNT 0. IDENTITY_HOLD False. GEOMETRY_HOLD False. RESCALE_COUNT 0. NEIGHBOR_COUNT 0. LIVE_MAXDIFF_MEASURED True. SCREEN_OK True. HOLD False.
- Highest measured absolute Spearman is 0.9942607335650446, EURUSD wait-note rolling level versus sealed #1248 first-to-max, inversion 0.015784680764949915, usable 19766. Absolute Spearman stayed below 0.995. Screen-resample best raw Spearman is 0.9716318807996775 EURUSD versus sealed quarter-to-mean and -0.9173676905244115 XAUUSD versus sealed window range. Screen-resample best rolling-level Spearman is 0.9941959507820246 EURUSD and 0.987278567567975 XAUUSD versus sealed first-to-max.
- Highest measured defined inversion is 0.9800766283524904, XAUUSD screen-resample raw versus sealed #1228 window range, usable 11745. Lowest measured defined inversion is 0.015784680764949915, EURUSD wait-note rolling level versus sealed #1248 first-to-max, usable 19766. A finite inversion with any usable pair stayed defined. Defined pair inversion stayed inside 0.01 and 0.99. Screen-resample EURUSD inversion versus sealed quarter-to-mean is 0.020437786680601523, usable 17223. Wait-note EURUSD raw Spearman versus sealed quarter-to-mean is 0.9717426230676772, inversion 0.021575659416936604, usable 17288. Wait-note rolling-level Spearman versus sealed quarter-to-mean is 0.6369510328964346.
- Min_children=8 nearest raw mean abs is sealed first-to-max on EURUSD at 4.860062515027651 and on XAUUSD at 7.7173808377467505. Both stay at or above 0.20.
- Screen resample min_children=4 nearest raw mean abs is sealed first-to-max on EURUSD at 4.868509615384616 and on XAUUSD at 8.47661416376097. Both stay at or above 0.20.
- Smallest finite overlap maxdiff remains 19.711805555555557, EURUSD rolling level versus sealed #1248 first-to-max. That figure is not 0. The accepted wait-note rematch of that pair is 19.711805555555557, n=8272, disagree 7038. Screen-resample rolling level rematched the same figure, n=8274, disagree 6992. Raw EURUSD versus sealed #1248 overlap maxdiff stayed 184.0. Smallest wait-note and screen-resample raw overlap maxdiff stayed 179.29166666666666 versus sealed #1243 quarter-to-mean.

The monotonic rescale hold did not fire. The cloud screen is not the desk seal.

Local prescreen hits **0/6**. EURUSD H1 Fail n_is=83 e_is=-0.11022686870821335; Clear n_is=28 e_is=0.4483344300228368; Both n_is=87 e_is=-0.039473985102683753. XAUUSD H1 Fail n_is=16 e_is=-0.06679744096283857; Clear n_is=7 e_is=-0.19240340769437433; Both n_is=17 e_is=0.009277264574535057. The full 24 did not open. The local cell counts matched the cloud figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status: `THICK_EDGE_BQSQTMXHTF_PRESCREEN_FAIL` **0/6**. Declared 24. Best positive OOS proxy is 0.00011633366586837262, about 0.0116%/day, on `XAUUSD-BQSQTMXHTF-H1-BqsqtmxClear-L24-M2-R48-TS48`, n_is=7, e_is=-0.19240340769437433, e_oos=0.2487036044276286, not admitted, below 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_bqsqtmx_seal_run.log`. Local recheck log `research/evidence/_bqsqtmx_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_broker_quoted_spread_quarter_to_max_htf_2026_12_12/`. Local screen finished 2026-12-13 05:37 HKT.

Runner next family, not opened: `none-broker-quoted-spread-quarter-to-max-opened-this-tip`. LOOK_H4 stayed 12.
Cloud screen commit `6cd9b268773bf40ab7107b46c17f9683b40aec7e`. The following commit records the local seal SHA. The screen commit is not moved.
Local seal commit `90a57d69f41c5cb47f4ad2ca56ec15c65643d928`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal.
Do not reseal #1248 or #1247. Do not reseal held #1246. Held #1219, held #1223, held #1246, and held change-threequarter-to-mean were not stacked as unique commits. #1248 was not resealed.
