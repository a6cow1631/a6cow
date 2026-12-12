# Broker quoted-spread mean-abs-change HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-mean-abs-change-htf`

## Frozen definition

Inside the look window, the level is the mean of the finite absolute bar-to-bar changes of the resampled broker spread. The level stays in broker-spread points. A window is dropped when fewer than 4 finite absolute changes remain. LOOK_H1=24. LOOK_H4=12.

The strategy arm is `|bqsmac_z|>=1.50` and `level>=BQSMAC_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `3.5652173913043477`. Modes are `BqsmacFail`, `BqsmacClear`, `BqsmacBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | 3.5652173913043477 | 2.455728136365892 | 1.7391304347826089 | 0.008415484491464294 |
| XAUUSD | 8308 | 0.0 | 11.821805410045522 | 6.956521739130435 | 0.5451372171401059 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. H4 look=12 stayed 2148 and 2243. Neighbor wait-note nearest compared mean abs: EURUSD 3.1141342669710252 tick-volume std ratio, XAUUSD 5.164106274378459 sealed abs-first-to-mean.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **6.092051091698322**, not 0. That overlap is EURUSD rolling level versus sealed tick-volume MAD ratio. Nearest |Spearman| 0.9945125115799582. Inversion range 0.012041805513480764 to 0.9662713432584742, inside 0.01 and 0.99.

Desk note: `internal/broker-quoted-spread-mean-abs-change-live-maxdiff-2026-12-13.md`.

This cloud screen is not the seal. Local desk seal follows.

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_mean_abs_change_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 2/6. Escalate full 24: true.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 132 | -0.1665 | 0.0315 | 0.000110 |
| EURUSD H1 Clear | 30 | -0.4601 | -0.5600 | -0.000172 |
| EURUSD H1 Both | 134 | -0.1589 | -0.0790 | -0.000290 |
| XAUUSD H1 Fail | 83 | 0.0680 | -0.3240 | -0.000398 |
| XAUUSD H1 Clear | 11 | -0.1077 | 0.4505 | 0.000053 |
| XAUUSD H1 Both | 88 | 0.1429 | -0.3240 | -0.000398 |

Status `THICK_EDGE_BQSMACHTF_ZERO_FAMILY_EXHAUSTED` 0/24. Best positive OOS proxy `0.0012078686649868795` on `GBPUSD-BQSMACHTF-H1-BqsmacBoth-L24-M2-R48-TS48`, not admitted. Near 0.61%/day: false.

Cloud screen SHA: `bc638179e07ab2c5404647626ef2952a83e5645a`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_mean_abs_change_htf_2026_12_12/`

## Stack

Opened from accepted #1251 head `5bc7024836df95f4b71eafc695d1a5f673c4b090`. Git base `cursor/broker-quoted-spread-abs-first-to-mean-htf-3a4a`. Not stacked on held #1246, held #1223, or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal

## Local screen

Local desk seal on DESKTOP-PKSLKH3. Cloud ZERO_FAMILY_EXHAUSTED 0/24 is not the seal. Cloud screen SHA `bc638179e07ab2c5404647626ef2952a83e5645a`.
Identity, near-constant, geometry, neighbor, Spearman rescale, desk inversion, locked H4 look=12, and live H1 maxdiff were rechecked on handed head `b33354bb4082c45e282b5d8d616bcffd24d7b391` before the screen. Geometry assert GEOM_OK. Strategy calls `compute_bqsmac_z_level(bars, look)`. Live series matches the written rebuild, maxdiff 0, at min_children=8 and at screen min_children=4. Inside the look window, the level is the mean of the finite absolute bar-to-bar changes of the resampled broker spread. The level stays in broker-spread points. A window is dropped when fewer than 4 finite absolute changes remain. Floor 3.5652173913043477. LOOK_H1=24. LOOK_H4=12. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

Local min_children=8 reprint matched the wait-note identity figures. EURUSD H1 bars 8342. EURUSD n=8318, median 3.5652173913043477, std 2.455728136365892, IQR 1.7391304347826089, near-median 0.008415484491464294. XAUUSD H1 bars 8332. XAUUSD n=8308, median 0.0, std 11.821805410045522, IQR 6.956521739130435, near-median 0.5451372171401059. Nearly constant did not fire. H4 look=12 finite EURUSD 2148, XAUUSD 2243. H4 rebuild maxdiff 0. H4 module maxdiff 0.

Named wait-note raw reprints matched. EURUSD sealed abs-first-to-mean 168.33333333333334, sealed last-to-max 208.7826086956522, sealed window range 183.65217391304347, held abs-last-to-mean 168.33333333333334, held low-time 16.565217391304348, sealed tick-volume std ratio 16.246956125292634. XAUUSD sealed abs-first-to-mean 1322.8804347826087, sealed last-to-max 1571.7391304347825, sealed window range 1383.1304347826087, held abs-last-to-mean 1322.8804347826087, held low-time 124.73913043478261.

Local screen H1 resample min_children=4. Seed 1223, 20000 pairs. EURUSD H1 bars 8344. EURUSD n=8320, median 3.5652173913043477, std 2.444920419332042, IQR 1.7391304347826089, near-median 0.008413461538461538. XAUUSD H1 bars 8341. XAUUSD n=8317, median 0.0, std 18.883828540619696, IQR 6.956521739130435, near-median 0.5452687267043405. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160. Nearly constant did not fire.

Accepted rematch figures rematched before the screen. Smallest overlap maxdiff 6.092051091698322. Highest |Spearman| 0.9945125115799582. Inversion range 0.012041805513480764 to 0.9662713432584742.

Hold if live maxdiff is 0 versus a sealed or held series, or if |Spearman| >=0.995, or if a defined pair inversion with any usable pair is <=0.01 or >=0.99, or a nearly constant level, or neighbor mean abs below 0.20. REPRINT_COUNT 0. IDENTITY_HOLD False. GEOMETRY_HOLD False. RESCALE_COUNT 0. NEIGHBOR_COUNT 0. LIVE_MAXDIFF_MEASURED True. SCREEN_OK True. HOLD False. Compared pair lines 792.
- Highest measured absolute Spearman is 0.9945125115799582, XAUUSD screen-resample raw versus sealed #1228 window range, inversion 0.012067395264116576, usable 13176. Absolute Spearman stayed below 0.995. Screen-resample best raw Spearman is -0.9309478867621576 EURUSD versus sealed first-to-max and 0.9945125115799582 XAUUSD versus sealed window range. Screen-resample best rolling-level Spearman is 0.9933591087550018 EURUSD versus sealed last-to-max and 0.9549164527686088 XAUUSD versus sealed change-threequarter-to-max. Wait-note rolling-level Spearman versus sealed last-to-max stayed 0.99343123323539.
- Highest measured defined inversion is 0.9662713432584742, XAUUSD wait-note raw versus sealed #1248 first-to-max, usable 11889. Lowest measured defined inversion is 0.012041805513480764, XAUUSD wait-note raw versus sealed #1228 window range, usable 13204. A finite inversion with any usable pair stayed defined. Defined pair inversion stayed inside 0.01 and 0.99. Wait-note XAUUSD raw Spearman versus sealed window range is 0.9944041598620317, desk inversion 0.012041805513480764, usable 13204. Screen-resample XAUUSD inversion versus sealed window range is 0.012067395264116576, usable 13176.
- Min_children=8 nearest raw mean abs is sealed tick-volume max ratio on EURUSD at 3.088612199340058 and sealed abs-first-to-mean on XAUUSD at 5.164106274378459. Both stay at or above 0.20.
- Screen resample min_children=4 nearest raw mean abs is sealed tick-volume max ratio on EURUSD at 3.086343056488618 and sealed abs-first-to-mean on XAUUSD at 5.850246047470434. Both stay at or above 0.20.
- Smallest finite overlap maxdiff remains 6.092051091698322, EURUSD rolling level versus sealed tick-volume MAD ratio. That figure is not 0. The accepted wait-note rematch of that pair is 6.092051091698322, n=8249, disagree 8249. Screen-resample rolling level rematched the same figure, n=8251, disagree 8251. Raw EURUSD versus sealed tick-volume max ratio overlap maxdiff stayed 16.243223036803823. Smallest wait-note and screen-resample raw overlap maxdiff stayed 16.243223036803823 versus sealed tick-volume max ratio.

The monotonic rescale hold did not fire. The cloud screen is not the desk seal.

Local prescreen hits **2/6**. EURUSD H1 Fail n_is=132 e_is=-0.1664951749677665; Clear n_is=30 e_is=-0.46012756606714; Both n_is=134 e_is=-0.1589355454906349. XAUUSD H1 Fail n_is=83 e_is=0.06801828580459801; Clear n_is=11 e_is=-0.10768684636570196; Both n_is=88 e_is=0.14290992941362737. The full 24 opened. Remaining 18 cells also failed. Pass 0/24. The local cell counts matched the cloud figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status: `THICK_EDGE_BQSMACHTF_ZERO_FAMILY_EXHAUSTED` **0/24**. Declared 24. Best positive OOS proxy is 0.0012078686649868795, about 0.1208%/day, on `GBPUSD-BQSMACHTF-H1-BqsmacBoth-L24-M2-R48-TS48`, n_is=204, e_is=-0.22211775751074442, e_oos=0.20340411467512448, not admitted, below 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_bqsmac_seal_run.log`. Local recheck log `research/evidence/_bqsmac_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_broker_quoted_spread_mean_abs_change_htf_2026_12_12/`. Local screen finished 2026-12-13 06:57 HKT.

Runner next family, not opened: `none-broker-quoted-spread-mean-abs-change-opened-this-tip`. LOOK_H4 stayed 12.
Cloud screen commit `bc638179e07ab2c5404647626ef2952a83e5645a`. The following commit records the local seal SHA. The screen commit is not moved.
Local seal commit `b1c7b2ded209d85c4ccdad039c14f96e1d2d9ec7`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal.
Do not reseal #1251, #1250, #1249, #1248, or #1247. Do not reseal held #1246. Held #1219, held #1223, held #1246, and held abs-last-to-mean were not stacked as unique commits. Abs-last-to-mean stays held and closed. #1251 was not resealed.
