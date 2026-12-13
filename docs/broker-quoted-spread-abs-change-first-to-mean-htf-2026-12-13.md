# Broker quoted-spread abs-change-first-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-abs-change-first-to-mean-htf`

## Frozen definition

Inside the look window, the first absolute change is the absolute difference of the first two resampled spreads. The level is the absolute gap from that first absolute change to the mean of the finite absolute changes in the same window. A window is dropped when either of the first two spreads is not finite, or when fewer than 4 finite absolute changes remain. The level stays in broker-spread points. LOOK_H1=24. LOOK_H4=12.

Sealed change first-to-mean keeps the sign of first absolute change minus that mean. This class keeps the absolute gap. Sealed abs-change-last-to-mean uses the last absolute change.

The strategy arm is `|bqsacftm_z|>=1.50` and `level>=BQSACFTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `3.8260869565217392`. Modes are `BqsacftmFail`, `BqsacftmClear`, `BqsacftmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | 3.8260869565217392 | 14.743874011503848 | 2.347826086956522 | 0.03390238037989901 |
| XAUUSD | 8308 | 0.0 | 31.910878686415014 | 6.956521739130435 | 0.5451372171401059 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. Screen H1 bars EURUSD 8344, XAUUSD 8341. Screen EURUSD std 14.744676328837114, XAUUSD std 56.66550685476985. H4 look=12 stayed 2148 and 2243. Neighbor wait-note nearest compared mean abs: EURUSD 3.887080924553352 sealed mean-abs-change, XAUUSD 3.474817357811225 sealed mean-abs-change. Screen nearest EURUSD 3.8945077341137124, XAUUSD 4.101301158967227, both sealed mean-abs-change.

## Worker live H1 maxdiff

Worker live H1 maxdiff is a measurement only, not a desk seal. HOLD false. Smallest finite overlap maxdiff **10.571708937198068**, not 0. That overlap is EURUSD rolling level versus sealed change first-to-mean. Worker raw reprint 34.08695652173913 is the wait-note and screen raw overlap versus that peer, not the smallest finite overlap. Highest |Spearman| 0.9874592221725857 is the screen-resample XAUUSD raw figure versus sealed mean-abs-change and stays below 0.995. Wait-note highest |Spearman| 0.9872825531509646. Highest rolling-level |Spearman| 0.9868103009884663. Lowest defined inversion 0.02096606904726626, usable 13498. Highest defined inversion 0.9518963922294172. Standing inversion on the highest rolling-level pair rematched 0.04041681725093362, usable 16602. Inversion stayed inside 0.01 and 0.99. USABLE_1_OR_2 0.

Worker note: `internal/broker-quoted-spread-abs-change-first-to-mean-live-maxdiff-2026-12-13.md`.

This cloud screen is not the seal. Do not ask the desk to seal yet.

## Stack

Opened from accepted #1256 record head `8cfaaef3e0dbf4d2a5aac834fca2b4bf7a8fb342`. Git base `cursor/broker-quoted-spread-abs-change-last-to-mean-htf-3a4a`. Not stacked on held #1246, held #1223, or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_abs_change_first_to_mean_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 2/6. Escalate full 24: true.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 223 | -0.20758727587038225 | -0.19431245268446526 | -0.0013448967375932022 |
| EURUSD H1 Clear | 15 | -0.3628990954421407 | -0.2558628543368788 | -0.0003134347173501534 |
| EURUSD H1 Both | 227 | -0.21115401990790875 | -0.22752794534568463 | -0.0016305362922943826 |
| XAUUSD H1 Fail | 88 | 0.08050677180220273 | 0.05528898481434679 | 0.00019719767849976535 |
| XAUUSD H1 Clear | 23 | 0.2065256601305957 | 0.012129883891253 | 0.000004964643073892733 |
| XAUUSD H1 Both | 90 | 0.09882594462524655 | 0.043306732040148406 | 0.00015699305816730752 |

Full 24 then ran. Status `THICK_EDGE_BQSACFTMHTF_ZERO_FAMILY_EXHAUSTED`. Pass 0/24. Best positive OOS proxy `0.0002801248361134615` on `GBPUSD-BQSACFTMHTF-H4-BqsacftmClear-L12-M1-R18-TS18`, not admitted. Near 0.61%/day: false. The screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160.

Cloud screen SHA: `da10d755cfd13eee56a70f1fa6551ab0f9257d71`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_abs_change_first_to_mean_htf_2026_12_12/`

## Local screen

Local desk seal on DESKTOP-PKSLKH3. Cloud screen is not the seal. Cloud screen SHA `da10d755cfd13eee56a70f1fa6551ab0f9257d71` is not the seal.
Identity, geometry, neighbor, and the accepted desk maxdiff figures were rechecked on handed head `0d7df41318f5b25338d0c3d642af2ea5e60c9e98` before the screen. Geometry assert GEOM_OK. Strategy calls `compute_bqsacftm_z_level`. Live series matches the written rebuild, maxdiff 0, at min_children=8 and at screen min_children=4. Inside the look window, the first absolute change is the absolute difference of the first two resampled spreads. The level is the absolute gap from that first absolute change to the mean of the finite absolute changes. A window is dropped when either of the first two spreads is not finite, or when fewer than 4 finite absolute changes remain. The level stays in broker-spread points. Floor 3.8260869565217392. LOOK_H1=24. LOOK_H4=12. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

Local min_children=8 reprint matched the wait-note identity figures. EURUSD H1 bars 8342. EURUSD n=8318, median 3.8260869565217392, std 14.743874011503848, IQR 2.347826086956522, near-median 0.03390238037989901. XAUUSD H1 bars 8332. XAUUSD n=8308, median 0.0, std 31.910878686415014, IQR 6.956521739130435, near-median 0.5451372171401059. Nearly constant did not fire. H4 look=12 finite EURUSD 2148, XAUUSD 2243. H4 bars 2160 / 2255. H4 rebuild maxdiff 0. H4 module maxdiff 0.

Local screen H1 resample min_children=4. Seed 1223, 20000 pairs. EURUSD H1 bars 8344. EURUSD n=8320, median 3.8260869565217392, std 14.744676328837114, IQR 2.347826086956522, near-median 0.03389423076923077. XAUUSD H1 bars 8341. XAUUSD n=8317, median 0.0, std 56.66550685476985, IQR 6.956521739130435, near-median 0.5452687267043405. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160. Nearly constant did not fire.

Accepted rematch figures rematched before the screen. Smallest finite overlap maxdiff 10.571708937198068. Highest absolute Spearman 0.9874592221725857. Desk lowest defined inversion 0.02096606904726626, usable 13498. Desk inversion on the highest rolling-level pair rematched 0.04047461302174306, usable 16603. Highest defined inversion 0.9518963922294172. Raw reprint 34.08695652173913 is the screen EURUSD raw overlap versus sealed change first-to-mean, not the desk smallest overlap. USABLE_1_OR_2 0. Rebuild maxdiff 0. Desk live maxdiff note stayed sha256 `a831e533a59b0e31b0f98b5e577b8e98f798cb835c603f1586546a154e02b33f`, size 25595.

Hold if live maxdiff is 0 versus a sealed or held series, or if |Spearman| >=0.995, or if a defined pair inversion with any usable pair is <=0.01 or >=0.99, or a nearly constant level, or neighbor mean abs below 0.20. HOLD False.
- Highest measured absolute Spearman is 0.9874592221725857, screen-resample XAUUSD raw versus sealed mean-abs-change. Absolute Spearman stayed below 0.995. Highest rolling-level absolute Spearman is 0.9868103009884663, screen-resample XAUUSD rolling level versus sealed change first-to-mean.
- Highest measured defined inversion is 0.9518963922294172, below 0.99. Desk lowest defined inversion is 0.02096606904726626, usable 13498, above 0.01. Desk inversion on the highest rolling-level pair is 0.04047461302174306, usable 16603. Defined pair inversion stayed inside 0.01 and 0.99.
- Min_children=8 nearest raw mean abs is sealed mean-abs-change on EURUSD at 3.887080924553352 and on XAUUSD at 3.474817357811225. Both stay at or above 0.20.
- Screen resample min_children=4 nearest raw mean abs is sealed mean-abs-change on EURUSD at 3.8945077341137124 and on XAUUSD at 4.101301158967227. Both stay at or above 0.20.
- Smallest finite overlap maxdiff remains 10.571708937198068, EURUSD rolling level versus sealed change first-to-mean, on both resamples. That figure is not 0.

The monotonic rescale hold did not fire. The cloud screen is not the desk seal.

Local prescreen hits **2/6**. EURUSD H1 Fail n_is=223 e_is=-0.20758727587038225; Clear n_is=15 e_is=-0.3628990954421407; Both n_is=227 e_is=-0.21115401990790875. XAUUSD H1 Fail n_is=88 e_is=0.08050677180220273; Clear n_is=23 e_is=0.2065256601305957; Both n_is=90 e_is=0.09882594462524655. Escalate gate is n_is>=50 and e_is>0. Two cells cleared that gate. The full 24 ran. The local cell counts matched the cloud figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status: `THICK_EDGE_BQSACFTMHTF_ZERO_FAMILY_EXHAUSTED` **0/24**. Declared 24. Best positive OOS proxy is 0.0002801248361134615, about 0.0280%/day, on `GBPUSD-BQSACFTMHTF-H4-BqsacftmClear-L12-M1-R18-TS18`, n_is=18, e_is=-0.44033898086548073, e_oos=0.4159429384715034, not admitted, below 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_bqsacftm_seal_run.log`. Local recheck log `research/evidence/_bqsacftm_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_broker_quoted_spread_abs_change_first_to_mean_htf_2026_12_12/`. Local screen finished 2026-12-13 09:23 HKT.

Runner next family, not opened: `none-broker-quoted-spread-abs-change-first-to-mean-opened-this-tip`. LOOK_H4 stayed 12.
Cloud screen commit `da10d755cfd13eee56a70f1fa6551ab0f9257d71`. The following commit records the local seal SHA. The screen commit is not moved.
Do not merge. Cloud screen is not the seal.
Local seal SHA: `9b1bedac6c417b20911589ca0eb79486db21c70d`
