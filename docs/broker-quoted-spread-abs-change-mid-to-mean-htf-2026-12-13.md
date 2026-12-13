# Broker quoted-spread abs-change-mid-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal. This handoff does not run the cloud screen.

Family: `broker-quoted-spread-abs-change-mid-to-mean-htf`

## Frozen definition

Inside the look window, absolute broker-spread changes are formed. The middle absolute change is the absolute change at index `diffs.size // 2`, matching sealed change mid-to-mean. The level is the absolute gap from that middle absolute change to the mean of the finite absolute changes in the same window. A window is dropped when the middle absolute change is not finite, or when fewer than 4 finite absolute changes remain. The level stays in broker-spread points. LOOK_H1=24. LOOK_H4=12.

Sealed change mid-to-mean keeps the sign of middle absolute change minus that mean. This class keeps the absolute gap. Sealed abs-change-first-to-mean uses the first absolute change. Sealed abs-change-last-to-mean uses the last absolute change. Sealed mean-abs-change is the window mean of absolute changes. Sealed abs-mid-to-mean is the absolute gap from the mid spread level to the window mean of the spreads.

The strategy arm is `|bqsacmtm_z|>=1.50` and `level>=BQSACMTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `3.8260869565217392`. Modes are `BqsacmtmFail`, `BqsacmtmClear`, `BqsacmtmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | 3.8260869565217392 | 14.376859395087942 | 2.260869565217391 | 0.03233950468862708 |
| XAUUSD | 8308 | 0.0 | 31.366547303729188 | 6.956521739130435 | 0.5451372171401059 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. Screen H1 bars EURUSD 8344, XAUUSD 8341. Screen EURUSD std 14.377686565690567, XAUUSD std 55.20500454420038. Those screen identity stds are screen-resample figures and are not a choice rematch. H4 look=12 stayed 2148 and 2243. H4 rebuild maxdiff 0. Neighbor wait-note nearest compared mean abs: EURUSD 3.675062985458461 sealed mean-abs-change, XAUUSD 3.4297377069770363 sealed mean-abs-change. Screen nearest EURUSD 3.6821227006688964, XAUUSD 4.028166510708815, both sealed mean-abs-change.

## Worker live H1 maxdiff

Worker live H1 maxdiff is a measurement only, not a desk figure and not a seal. HOLD false. Smallest finite overlap maxdiff **8.589749396135264**, not 0. That overlap is wait-note and screen EURUSD rolling level versus sealed change first-to-mean. Worker raw reprint 34.869565217391305 is the wait-note and screen EURUSD raw overlap versus sealed change mid-to-mean, not the smallest finite overlap. Highest |Spearman| 0.9903145234977397 is the screen-resample XAUUSD rolling level versus sealed abs-mid-to-mean and stays below 0.995. Wait-note highest |Spearman| 0.9901135581490269. Highest raw |Spearman| 0.9881678936666252. Lowest defined inversion 0.020374898125509373, usable 13497. Highest defined inversion 0.9521048651373835. Standing inversion on the highest rolling-level pair rematched 0.0338452273411623, usable 16605. Inversion stayed inside 0.01 and 0.99. USABLE_1_OR_2 0.

Named raw maxdiffs rematched the accepted full measure on the wait-note resample: sealed abs-change-first-to-mean 168.0 / 1320.2608695652175, sealed abs-change-last-to-mean 168.0 / 1320.2608695652175, sealed mean-abs-change 158.43478260869563 / 1194.521739130435, sealed abs-first-to-mean 168.33333333333334 / 1322.8804347826087, sealed change mid-to-mean 34.869565217391305 / 251.47826086956522, sealed window range 190.04347826086956 / 1383.1304347826087.

Worker note: `internal/broker-quoted-spread-abs-change-mid-to-mean-live-maxdiff-2026-12-13.md`.

This handoff does not run the cloud screen. Cloud clear is not the seal. Do not ask the desk. Do not start a desk job.

## Stack

Opened from accepted #1257 record head `e584d43a8e9921ef8d397ab81bfa354edaaa5715`. Git base `cursor/broker-quoted-spread-abs-change-first-to-mean-htf-3a4a`. Stacked on #1257. Not stacked on held #1246, held #1223, or held #1219. Abs-change-quarter-to-mean and abs-change-threequarter-to-mean stay unchosen.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal
- Do not screen in this handoff

## Local screen

Local desk seal on DESKTOP-PKSLKH3. Cloud screen is not the seal. This handoff did not run the cloud screen. There is no cloud screen SHA.
Identity, geometry, neighbor, and the accepted desk maxdiff figures were rechecked on handed head `6aa5a524e8ae9388cef0f924360fba6827d2bd46` before the screen. Geometry assert GEOM_OK. Strategy calls `compute_bqsacmtm_z_level`. Live series matches the written rebuild, maxdiff 0, at min_children=8 and at screen min_children=4. Inside the look window, absolute broker-spread changes are formed. The middle absolute change is the absolute change at index `diffs.size // 2`. The level is the absolute gap from that middle absolute change to the mean of the finite absolute changes. A window is dropped when the middle absolute change is not finite, or when fewer than 4 finite absolute changes remain. The level stays in broker-spread points. Floor 3.8260869565217392. LOOK_H1=24. LOOK_H4=12. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

Local min_children=8 reprint matched the wait-note identity figures. EURUSD H1 bars 8342. EURUSD n=8318, median 3.8260869565217392, std 14.376859395087942, IQR 2.260869565217391, near-median 0.03233950468862708. XAUUSD H1 bars 8332. XAUUSD n=8308, median 0.0, std 31.366547303729188, IQR 6.956521739130435, near-median 0.5451372171401059. Nearly constant did not fire. H4 look=12 finite EURUSD 2148, XAUUSD 2243. H4 bars 2160 / 2255. H4 rebuild maxdiff 0. H4 module maxdiff 0.

Local screen H1 resample min_children=4. Seed 1223, 20000 pairs. EURUSD H1 bars 8344. EURUSD n=8320, median 3.8260869565217392, std 14.377686565690567, IQR 2.260869565217391, near-median 0.03233173076923077. XAUUSD H1 bars 8341. XAUUSD n=8317, median 0.0, std 55.20500454420038, IQR 6.956521739130435, near-median 0.5452687267043405. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160. Nearly constant did not fire.

Accepted rematch figures rematched before the screen. Smallest finite overlap maxdiff 8.589749396135264. Highest absolute Spearman 0.9903145234977397. Desk lowest defined inversion 0.020374898125509373, usable 13497. Desk inversion on the highest rolling-level pair rematched 0.03384318920871974, usable 16606. Highest defined inversion 0.9521048651373835, usable 11901. Raw reprint 34.869565217391305 is the screen EURUSD raw overlap versus sealed change mid-to-mean, not the desk smallest overlap. USABLE_1_OR_2 0. Rebuild maxdiff 0. Desk live maxdiff note stayed sha256 `a9f8ba6becc991c2ec03e413699a4b8b91594de05ed8c641c0cc5b167fb099e7`, size 28110.

Hold if live maxdiff is 0 versus a sealed or held series, or if |Spearman| >=0.995, or if a defined pair inversion with any usable pair is <=0.01 or >=0.99, or a nearly constant level, or neighbor mean abs below 0.20. HOLD False.
- Highest measured absolute Spearman is 0.9903145234977397, screen-resample XAUUSD rolling level versus sealed abs-mid-to-mean. Absolute Spearman stayed below 0.995.
- Highest measured defined inversion is 0.9521048651373835, usable 11901, below 0.99. Desk lowest defined inversion is 0.020374898125509373, usable 13497, above 0.01. Desk inversion on the highest rolling-level pair is 0.03384318920871974, usable 16606. Defined pair inversion stayed inside 0.01 and 0.99.
- Min_children=8 nearest raw mean abs is sealed mean-abs-change on EURUSD at 3.675062985458461 and on XAUUSD at 3.4297377069770363. Both stay at or above 0.20.
- Screen resample min_children=4 nearest raw mean abs is sealed mean-abs-change on EURUSD at 3.6821227006688964 and on XAUUSD at 4.028166510708815. Both stay at or above 0.20.
- Smallest finite overlap maxdiff remains 8.589749396135264, EURUSD rolling level versus sealed change first-to-mean, on both resamples. That figure is not 0.

The monotonic rescale hold did not fire. The cloud screen is not the desk seal.

Local prescreen hits **0/6**. EURUSD H1 Fail n_is=221 e_is=-0.2401669362702069; Clear n_is=30 e_is=-0.059999999999990825; Both n_is=222 e_is=-0.22005396001176694. XAUUSD H1 Fail n_is=85 e_is=-0.052644973121785364; Clear n_is=18 e_is=-0.17737170567175692; Both n_is=93 e_is=-0.04800027992538047. Escalate gate is n_is>=50 and e_is>0. No cell cleared that gate. The full 24 did not run. The local screen used the standing H1 resample min_children=4.

Status: `THICK_EDGE_BQSACMTMHTF_PRESCREEN_FAIL` **0/6**. Declared 24. Best positive OOS proxy is 0.0009784675808149198, about 0.0978%/day, on `EURUSD-BQSACMTMHTF-H1-BqsacmtmFail-L24-M2-R48-TS48`, n_is=221, e_is=-0.2401669362702069, e_oos=0.14522583854140636, not admitted, below 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_bqsacmtm_seal_run.log`. Local recheck log `research/evidence/_bqsacmtm_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_broker_quoted_spread_abs_change_mid_to_mean_htf_2026_12_12/`. Local screen finished 2026-12-13 09:57 HKT.

Runner next family, not opened: `none-broker-quoted-spread-abs-change-mid-to-mean-opened-this-tip`. LOOK_H4 stayed 12.
No cloud screen was run. The following commit records the local seal SHA.
Local seal commit `17187e57ac706f881ae0b8d637e7ddc042fb095f`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal.
