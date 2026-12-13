# Broker quoted-spread abs-change-threequarter-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal. This handoff does not run the cloud screen.

Family: `broker-quoted-spread-abs-change-threequarter-to-mean-htf`

## Frozen definition

Inside the look window, absolute broker-spread changes are formed. The third-quarter absolute change is the absolute change at index `(3 * diffs.size) // 4`, matching held change-threequarter-to-mean. The level is the absolute gap from that third-quarter absolute change to the mean of the finite absolute changes in the same window. A window is dropped when the third-quarter absolute change is not finite, or when fewer than 4 finite absolute changes remain. The level stays in broker-spread points. LOOK_H1=24. LOOK_H4=12.

Held change-threequarter-to-mean keeps the sign of third-quarter absolute change minus that mean. This class keeps the absolute gap. Sealed abs-change-quarter-to-mean uses the first-quarter absolute change. Sealed abs-change-mid-to-mean uses the middle absolute change. Sealed abs-change-first-to-mean uses the first absolute change. Sealed abs-change-last-to-mean uses the last absolute change. Sealed mean-abs-change is the window mean of absolute changes. Sealed abs-threequarter-to-mean is the absolute gap from the third-quarter spread level to the window mean of the spreads.

The strategy arm is `|bqsac3qtm_z|>=1.50` and `level>=BQSAC3QTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `3.8260869565217392`. Modes are `Bqsac3qtmFail`, `Bqsac3qtmClear`, `Bqsac3qtmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | 3.8260869565217392 | 14.389255388049886 | 2.260869565217391 | 0.03221928348160615 |
| XAUUSD | 8308 | 0.0 | 31.321345688049643 | 6.956521739130435 | 0.5451372171401059 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. Screen H1 bars EURUSD 8344, XAUUSD 8341. Screen EURUSD std 14.3900657153324, XAUUSD std 55.181330592676076. Those screen identity stds are screen-resample figures and rematched the accepted full measure. Screen EURUSD IQR 2.260869565217391, near-median 0.03221153846153846. Screen XAUUSD IQR 6.956521739130435, near-median 0.5452687267043405. H4 look=12 stayed 2148 and 2243. H4 rebuild maxdiff 0. Neighbor wait-note nearest compared mean abs: EURUSD 3.6869701119625327 sealed mean-abs-change, XAUUSD 3.386165246697787 sealed mean-abs-change. Screen nearest EURUSD 3.6940269648829434, XAUUSD 3.9854776230977937, both sealed mean-abs-change.

## Accepted worker live H1 maxdiff

Worker live H1 maxdiff is accepted. HOLD false. Smallest finite overlap maxdiff **10.654589371980675**, not 0. That overlap is wait-note and screen EURUSD rolling level versus held change-threequarter-to-mean. Raw reprint 34.869565217391305 is the wait-note and screen EURUSD raw overlap versus held change-threequarter-to-mean, not the smallest finite overlap. Highest |Spearman| 0.9926144407099392 is the screen-resample XAUUSD rolling level versus sealed abs-change-mid-to-mean and stays below 0.995. Highest raw |Spearman| 0.9881954535678575. Prior recheck 0.9918500796544941. Lowest defined inversion 0.020969176052163602, usable 13496. Lowest defined rolling-level inversion 0.026020961329960245, usable 16602. Highest defined inversion 0.9531460296096904, usable 11888. Worker standing inversion stays comparison only. Both stay inside 0.01 and 0.99. USABLE_1_OR_2 0.

Named raw maxdiffs rematched the accepted full measure on the wait-note resample: sealed abs-change-quarter-to-mean 161.91304347826087 / 1194.521739130435, sealed abs-change-mid-to-mean 158.43478260869563 / 1194.521739130435, sealed abs-change-first-to-mean 168.0 / 1320.2608695652175, sealed abs-change-last-to-mean 168.0 / 1320.2608695652175, sealed abs-threequarter-to-mean 160.33333333333334 / 1260.0108695652175, sealed mean-abs-change 157.91304347826087 / 1194.521739130435, sealed abs-first-to-mean 168.33333333333334 / 1322.8804347826087, held change-threequarter-to-mean 34.869565217391305 / 251.47826086956522, sealed window range 191.7826086956522 / 1383.1304347826087.

Worker note: `internal/broker-quoted-spread-abs-change-threequarter-to-mean-live-maxdiff-2026-12-13.md`. Full-measure note: `internal/broker-quoted-spread-abs-change-threequarter-to-mean-full-measure-2026-12-13.md`.

This handoff does not run the cloud screen. Cloud clear is not the seal. Do not ask the desk. Do not start a desk job.

## Stack

Opened from accepted #1259 record head `9965c00748c8b757a26cc948764d96f6292c91a9`. Git base `cursor/broker-quoted-spread-abs-change-quarter-to-mean-htf-3a4a`. Not stacked on held #1246, held #1223, or held #1219. This class branch handoff does not open a PR.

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
Identity, geometry, neighbor, and the accepted desk maxdiff figures were rechecked on handed head `92421f7f7a32c2efea7d0875f163eda669ffaf84` before the screen. Geometry assert GEOM_OK. Strategy calls `compute_bqsac3qtm_z_level`. Live series matches the written rebuild, maxdiff 0, at min_children=8 and at screen min_children=4. Inside the look window, absolute broker-spread changes are formed. The third-quarter absolute change is the absolute change at index `(3 * diffs.size) // 4`. The level is the absolute gap from that third-quarter absolute change to the mean of the finite absolute changes. A window is dropped when the third-quarter absolute change is not finite, or when fewer than 4 finite absolute changes remain. The level stays in broker-spread points. Floor 3.8260869565217392. LOOK_H1=24. LOOK_H4=12. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

Local min_children=8 reprint matched the wait-note identity figures. EURUSD H1 bars 8342. EURUSD n=8318, median 3.8260869565217392, std 14.389255388049886, IQR 2.260869565217391, near-median 0.03221928348160615. XAUUSD H1 bars 8332. XAUUSD n=8308, median 0.0, std 31.321345688049643, IQR 6.956521739130435, near-median 0.5451372171401059. Nearly constant did not fire. H4 look=12 finite EURUSD 2148, XAUUSD 2243. H4 bars 2160 / 2255. H4 rebuild maxdiff 0. H4 module maxdiff 0.

Local screen H1 resample min_children=4. Seed 1223, 20000 pairs. EURUSD H1 bars 8344. EURUSD n=8320, median 3.8260869565217392, std 14.3900657153324, IQR 2.260869565217391, near-median 0.03221153846153846. XAUUSD H1 bars 8341. XAUUSD n=8317, median 0.0, std 55.181330592676076, IQR 6.956521739130435, near-median 0.5452687267043405. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160. Nearly constant did not fire.

Accepted rematch figures rematched before the screen. Smallest finite overlap maxdiff 10.654589371980675. Highest absolute Spearman 0.9926144407099392. Desk lowest defined inversion 0.020969176052163602, usable 13496. Desk inversion on the highest rolling-level pair rematched 0.026079624164307657, usable 16603. Highest defined inversion 0.9531460296096904, usable 11888. Raw reprint 34.869565217391305 is the wait-note and screen EURUSD raw overlap versus held change-threequarter-to-mean, not the desk smallest overlap. USABLE_1_OR_2 0. Rebuild maxdiff 0. Desk live maxdiff note stayed sha256 `bca78ff71491f2851f2f47db70dc6ef17474414e6d57df7bbcc222ed915b6f53`, size 32814.

Hold if live maxdiff is 0 versus a sealed or held series, or if |Spearman| >=0.995, or if a defined pair inversion with any usable pair is <=0.01 or >=0.99, or a nearly constant level, or neighbor mean abs below 0.20. HOLD False.
- Highest measured absolute Spearman is 0.9926144407099392, screen-resample XAUUSD rolling level versus sealed abs-change-mid-to-mean. Absolute Spearman stayed below 0.995.
- Highest measured defined inversion is 0.9531460296096904, usable 11888, below 0.99. Desk lowest defined inversion is 0.020969176052163602, usable 13496, above 0.01. Desk inversion on the highest rolling-level pair is 0.026079624164307657, usable 16603. Defined pair inversion stayed inside 0.01 and 0.99.
- Min_children=8 nearest raw mean abs is sealed mean-abs-change on EURUSD at 3.6869701119625327 and on XAUUSD at 3.386165246697787. Both stay at or above 0.20.
- Screen resample min_children=4 nearest raw mean abs is sealed mean-abs-change on EURUSD at 3.6940269648829434 and on XAUUSD at 3.9854776230977937. Both stay at or above 0.20.
- Smallest finite overlap maxdiff remains 10.654589371980675, EURUSD rolling level versus held change-threequarter-to-mean, on both resamples. That figure is not 0.

The monotonic rescale hold did not fire. The cloud screen is not the desk seal.

Local prescreen hits **2/6**. EURUSD H1 Fail n_is=219 e_is=-0.16106462823722725; Clear n_is=23 e_is=-0.24186364584174994; Both n_is=220 e_is=-0.16560524356342188. XAUUSD H1 Fail n_is=85 e_is=0.06598261268017784; Clear n_is=10 e_is=0.252136729396071; Both n_is=95 e_is=0.020546817240503813. Escalate gate is n_is>=50 and e_is>0. XAUUSD H1 Fail and XAUUSD H1 Both cleared that gate. The full 24 ran. Pass 0/24. The local screen used the standing H1 resample min_children=4.

Status: `THICK_EDGE_BQSAC3QTMHTF_ZERO_FAMILY_EXHAUSTED` **0/24**. Declared 24. Best positive OOS proxy is 0.0005228674748372763, about 0.0523%/day, on `EURUSD-BQSAC3QTMHTF-H1-Bqsac3qtmFail-L24-M2-R48-TS48`, n_is=219, e_is=-0.16106462823722725, e_oos=0.07690574532923151, not admitted, below 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_bqsac3qtm_seal_run.log`. Local recheck log `research/evidence/_bqsac3qtm_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_broker_quoted_spread_abs_change_threequarter_to_mean_htf_2026_12_12/`. Local screen finished 2026-12-13 11:06 HKT.

Runner next family, not opened: `none-broker-quoted-spread-abs-change-threequarter-to-mean-opened-this-tip`. LOOK_H4 stayed 12.
No cloud screen was run. The following commit records the local seal SHA.
Local seal commit `cc42e3be5d2858e46ac6bc5cec14a734115c56f2`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal.
