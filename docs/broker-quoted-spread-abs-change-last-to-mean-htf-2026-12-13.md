# Broker quoted-spread abs-change-last-to-mean HTF — 2026-12-13

RESEARCH_ONLY. `ENABLE=false`. `ALLOW_SEND=false`. Claimable stays **0.2782%/day**. Cloud screen is not the seal.

Family: `broker-quoted-spread-abs-change-last-to-mean-htf`

## Frozen definition

Inside the look window, the last absolute change is the absolute difference of the last two resampled spreads. The level is the absolute gap from that last absolute change to the mean of the finite absolute changes in the same window. A window is dropped when either of the last two spreads is not finite, or when fewer than 4 finite absolute changes remain. The level stays in broker-spread points. LOOK_H1=24. LOOK_H4=12.

Sealed change last-to-mean keeps the sign of last absolute change minus that mean. This class keeps the absolute gap.

The strategy arm is `|bqsacltm_z|>=1.50` and `level>=BQSACLTM_FLOOR`. Floor is locked at the EURUSD H1 wait-note median `3.8260869565217392`. Modes are `BqsacltmFail`, `BqsacltmClear`, `BqsacltmBoth`.

## Wait-note identity

Wait-note resample `resample_ohlc(bars, 60, 8)`. Source `local_npz_cache_force_fetch_false`.

| Book | n | median | std | IQR | near-median |
| --- | ---: | ---: | ---: | ---: | ---: |
| EURUSD | 8318 | 3.8260869565217392 | 14.725477830331629 | 2.347826086956522 | 0.034022601586919936 |
| XAUUSD | 8308 | 0.0 | 31.90123704177107 | 6.956521739130435 | 0.5451372171401059 |

H4 look=12 finite counts: EURUSD 2148, XAUUSD 2243.

Strategy level versus the wait-note rebuild is maxdiff **0** at screen resample `min_children=4` and wait-note resample `min_children=8`. Geometry assert `GEOM_OK`. Screen-resample finite counts: EURUSD 8320, XAUUSD 8317. Screen H1 bars EURUSD 8344, XAUUSD 8341. Screen EURUSD std 14.72630653735613, XAUUSD std 56.67590257962073. H4 look=12 stayed 2148 and 2243. Neighbor wait-note nearest compared mean abs: EURUSD 3.8801708186541495 sealed mean-abs-change, XAUUSD 3.4870004814636495 sealed mean-abs-change. Screen nearest EURUSD 3.887599289297659, XAUUSD 4.119995190573524, both sealed mean-abs-change.

## Desk live H1 maxdiff

Desk accepted live H1 maxdiff. HOLD false. Smallest finite overlap maxdiff **14.272192028985502**, not 0. That overlap is EURUSD rolling level versus sealed #1235 change last-to-mean. Worker reprint 34.08695652173913 is the wait-note and screen raw overlap versus that peer, not the desk figure. Highest |Spearman| 0.9901874780441794 is the screen figure and stays below 0.995. Wait-note highest |Spearman| 0.9898807080516171. Lowest defined inversion 0.019680378810298906, usable 13516. Highest defined inversion 0.9508816120906801. Desk inversion on the highest-Spearman pair is 0.036905478627332934, usable 16610. Standing inversion on that pair rematched 0.0368474923234391, usable 16609. Inversion stayed inside 0.01 and 0.99. USABLE_1_OR_2 0.

Desk note: `internal/broker-quoted-spread-abs-change-last-to-mean-live-maxdiff-2026-12-13.md`.

This cloud screen is not the seal. Do not ask the desk to seal yet.

## Stack

Opened from accepted #1255 record head `4f0bd32f468b711a6197dfc83dc17d5e01b18ae9`. Git base `cursor/broker-quoted-spread-abs-threequarter-to-mean-htf-3a4a`. Not stacked on held #1246, held #1223, or held #1219.

## Locks

- ENABLE=false
- ALLOW_SEND=false
- Claimable 0.2782%/day
- LOOK_H1=24
- LOOK_H4=12
- Do not merge
- Cloud screen is not the seal

## Cloud prescreen

Command: `python lib/a6research/scripts/run_broker_quoted_spread_abs_change_last_to_mean_htf_v1.py`

Prescreen is EURUSD+XAUUSD H1, 6 declared cells. Gate is `n_is>=50` and `e_is>0`. Hits 0/6. Escalate full 24: false.

| Cell | n_is | e_is | e_oos | proxy_oos |
| --- | ---: | ---: | ---: | ---: |
| EURUSD H1 Fail | 221 | -0.2722730925189726 | -0.155323979928373 | -0.0010560180753615967 |
| EURUSD H1 Clear | 25 | -0.23244855280052687 | -0.343457499048953 | -0.00031555431643800016 |
| EURUSD H1 Both | 221 | -0.2722730925189726 | -0.155323979928373 | -0.0010560180753615967 |
| XAUUSD H1 Fail | 76 | -0.13647190519551147 | 0.07068032162420554 | 0.0002314301257014753 |
| XAUUSD H1 Clear | 12 | -0.13842634213614421 | -1.0495462648372265 | -0.00012273401180490546 |
| XAUUSD H1 Both | 79 | -0.10957143105300611 | 0.07068032162420554 | 0.0002314301257014753 |

Status `THICK_EDGE_BQSACLTMHTF_PRESCREEN_FAIL`. Best positive OOS proxy `0.0002314301257014753` on `XAUUSD-BQSACLTMHTF-H1-BqsacltmFail-L24-M2-R48-TS48`, not admitted. Near 0.61%/day: false.

Cloud screen SHA: `431d052fe932fa50f15b0310bd3d55e8010cf649`

Evidence: `research/evidence/thick_edge_broker_quoted_spread_abs_change_last_to_mean_htf_2026_12_12/`

## Local screen

Local desk seal on DESKTOP-PKSLKH3. Cloud PRESCREEN_FAIL 0/6 is not the seal. Cloud screen SHA `431d052fe932fa50f15b0310bd3d55e8010cf649`.
Identity, geometry, neighbor, and the accepted desk maxdiff figures were rechecked on handed head `2cae559ec10be6666c2ea53403aebaf870ef3f09` before the screen. Geometry assert GEOM_OK. Strategy calls `compute_bqsacltm_z_level`. Live series matches the written rebuild, maxdiff 0, at min_children=8 and at screen min_children=4. Inside the look window, the last absolute change is the absolute difference of the last two resampled spreads. The level is the absolute gap from that last absolute change to the mean of the finite absolute changes. A window is dropped when either of the last two spreads is not finite, or when fewer than 4 finite absolute changes remain. The level stays in broker-spread points. Floor 3.8260869565217392. LOOK_H1=24. LOOK_H4=12. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

Local min_children=8 reprint matched the wait-note identity figures. EURUSD H1 bars 8342. EURUSD n=8318, median 3.8260869565217392, std 14.725477830331629, IQR 2.347826086956522, near-median 0.034022601586919936. XAUUSD H1 bars 8332. XAUUSD n=8308, median 0.0, std 31.90123704177107, IQR 6.956521739130435, near-median 0.5451372171401059. Nearly constant did not fire. H4 look=12 finite EURUSD 2148, XAUUSD 2243. H4 rebuild maxdiff 0. H4 module maxdiff 0.

Local screen H1 resample min_children=4. Seed 1223, 20000 pairs. EURUSD H1 bars 8344. EURUSD n=8320, median 3.8260869565217392, std 14.72630653735613, IQR 2.347826086956522, near-median 0.034014423076923074. XAUUSD H1 bars 8341. XAUUSD n=8317, median 0.0, std 56.67590257962073, IQR 6.956521739130435, near-median 0.5452687267043405. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160. Nearly constant did not fire.

Accepted rematch figures rematched before the screen. Smallest finite overlap maxdiff 14.272192028985502. Highest absolute Spearman 0.9901874780441794. Desk lowest defined inversion 0.019680378810298906, usable 13516. Standing inversion on that pair rematched 0.019680378810298906, usable 13516. Desk inversion on the highest-Spearman pair rematched 0.036905478627332934, usable 16610. Standing inversion on that pair rematched 0.0368474923234391, usable 16609. Highest defined inversion 0.9508816120906801. Worker reprint 34.08695652173913 is the screen EURUSD raw overlap versus sealed change last-to-mean, not the desk figure. USABLE_1_OR_2 0. Rebuild maxdiff 0. Desk live maxdiff note stayed sha256 `006ec54b36c7caed3a9ef6e29208629d71b7f0a80659bb181b149e8f929de8ff`, size 34687.

Hold if live maxdiff is 0 versus a sealed or held series, or if |Spearman| >=0.995, or if a defined pair inversion with any usable pair is <=0.01 or >=0.99, or a nearly constant level, or neighbor mean abs below 0.20. HOLD False.
- Highest measured absolute Spearman is 0.9901874780441794, screen-resample XAUUSD rolling level versus sealed change last-to-mean. Absolute Spearman stayed below 0.995.
- Highest measured defined inversion is 0.9508816120906801, wait-note XAUUSD raw versus sealed first-to-max. Desk lowest defined inversion is 0.019680378810298906, usable 13516, wait-note XAUUSD raw versus sealed mean-abs-change. Defined pair inversion stayed inside 0.01 and 0.99. USABLE_1_OR_2 0.
- Min_children=8 nearest raw mean abs is sealed mean-abs-change on EURUSD at 3.8801708186541495 and on XAUUSD at 3.4870004814636495. Both stay at or above 0.20.
- Screen resample min_children=4 nearest raw mean abs is sealed mean-abs-change on EURUSD at 3.887599289297659 and on XAUUSD at 4.119995190573524. Both stay at or above 0.20.
- Smallest finite overlap maxdiff remains 14.272192028985502, EURUSD rolling level versus sealed change last-to-mean. That figure is not 0.

The monotonic rescale hold did not fire. The cloud screen is not the desk seal.

Local prescreen hits **0/6**. EURUSD H1 Fail n_is=221 e_is=-0.2722730925189726; Clear n_is=25 e_is=-0.23244855280052687; Both n_is=221 e_is=-0.2722730925189726. XAUUSD H1 Fail n_is=76 e_is=-0.13647190519551147; Clear n_is=12 e_is=-0.13842634213614421; Both n_is=79 e_is=-0.10957143105300611. Escalate gate is n_is>=50 and e_is>0. No cell cleared that gate. The full 24 did not run. The local cell counts matched the cloud figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status: `THICK_EDGE_BQSACLTMHTF_PRESCREEN_FAIL` **0/6**. Declared 24. Best positive OOS proxy is 0.0002314301257014753, about 0.0231%/day, on `XAUUSD-BQSACLTMHTF-H1-BqsacltmFail-L24-M2-R48-TS48`, n_is=76, e_is=-0.13647190519551147, e_oos=0.07068032162420554, not admitted, below 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_bqsacltm_seal_run.log`. Local recheck log `research/evidence/_bqsacltm_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_broker_quoted_spread_abs_change_last_to_mean_htf_2026_12_12/`. Local screen finished 2026-12-13 08:51 HKT.

Runner next family, not opened: `none-broker-quoted-spread-abs-change-last-to-mean-opened-this-tip`. LOOK_H4 stayed 12.
Cloud screen commit `431d052fe932fa50f15b0310bd3d55e8010cf649`. The following commit records the local seal SHA. The screen commit is not moved.
Local seal commit `db87a0bcb8210f9d56eee147dc5441845a6a42e7`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal.
Do not reseal #1255, #1254, #1253, #1252, or #1251. Do not reseal held #1246. Held #1219, held #1223, and held #1246 were not stacked as unique commits.
