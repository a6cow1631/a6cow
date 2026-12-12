# broker-quoted-spread-window-range-htf — Track 1 BQSWR

整理時間：2026-12-13 01:11（香港時間 UTC+8）
Worker：local cache · Exness M5
Branch：`cursor/broker-quoted-spread-window-range-htf-3a4a`
Cloud screen：`THICK_EDGE_BQSWRHTF_ZERO_FAMILY_EXHAUSTED` 0／24. Prescreen hits 2／6, full 24 opened.
Cloud screen SHA `49dcdc107efa63859e85643228bed69242ee5ae4`. Cloud screen is not the seal.
Local desk seal：`THICK_EDGE_BQSWRHTF_ZERO_FAMILY_EXHAUSTED` 0／24. Prescreen hits 2／6, full 24 opened.
The following commit records this SHA. The screen commit is not moved.
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## Upstream
- Accepted #1225 head `9d2852cd9daeadd3675903e14372c6e160c94b69`
- This tip is built from that accepted head only.
- Not stacked on held #1219 or held #1223.
- Desk live H1 maxdiff accepted. HOLD false. Smallest finite overlap maxdiff 70.51224234687587, not 0.
- LOOK_H1 stayed 24. LOOK_H4 stayed 12.

## Mechanism
- Live series：look-window max minus min of resampled broker spread, in broker-spread points.
- A window with fewer than 4 finite spreads is dropped.
- Floor 44.0, the EURUSD H1 median of the frozen wait-note series.
- Generated level matches the probe series, maxdiff 0, at min_children=8 and min_children=4.
- Geometry assert GEOM_OK. Modes BqswrFail / BqswrClear / BqswrBoth.

## Gates
- Identity cleared. EURUSD H1 n=8318 median 44.0 std 28.398088576177347 IQR 22.0 near-median 0.03750901659052657. XAUUSD H1 n=8308 median 0.0 std 115.4520544074475 IQR 80.0 near-median 0.5451372171401059. Rebuild maxdiff 0.
- Geometry cleared. H4 look=12 finite EURUSD 2148, XAUUSD 2243.
- Neighbor cleared. EURUSD nearest mean abs 51.22224258534052. XAUUSD nearest held quoted-spread level mean abs 52.05221101611434.
- Spearman rescale cleared. Highest |Spearman| EURUSD held quoted-spread level 0.8585484711563844.
- Live H1 maxdiff accepted. Smallest finite overlap maxdiff 70.51224234687587.
- Source `local_npz_cache_force_fetch_false`.

## Cloud screen
- Prescreen hits 2／6. Full 24 opened. `THICK_EDGE_BQSWRHTF_ZERO_FAMILY_EXHAUSTED` 0／24.
- EURUSD H1 Fail n_is=128 e_is=−0.3104961331983225; Clear n_is=33 e_is=−0.5511434562723582; Both n_is=133 e_is=−0.2973195868374835.
- XAUUSD H1 Fail n_is=79 e_is=+0.11218552758230758; Clear n_is=10 e_is=+0.28649909548144975, below the n_is≥50 prescreen sample gate; Both n_is=82 e_is=+0.14285387664012938.
- Best positive OOS proxy ≈0.0502%/day on `GBPUSD-BQSWRHTF-H1-BqswrFail-L24-M2-R48-TS48`, not admitted, below 0.611%/day.
- ENABLE=false. ALLOW_SEND=false. Claimable stays 0.2782.
Cloud screen is not the seal. Do not treat the cloud ZERO_FAMILY_EXHAUSTED 0／24 as the seal.
Do not merge #1225 or #1227. Do not reseal. Do not seal held #1223 or held #1219.

## Local screen
Local desk seal on DESKTOP-PKSLKH3. Cloud screen is not the seal.
Identity, near-constant, geometry, neighbor, Spearman rescale, desk inversion, locked H4 look=12, and live H1 maxdiff recheck cleared before the screen. Geometry assert GEOM_OK. Strategy calls `compute_bqswr_z_level(bars, look)`. Live series matches the written rebuild, maxdiff 0, at min_children=8 and at screen min_children=4. Inside the look window, the level is the maximum finite resampled broker spread minus the minimum finite resampled broker spread. The level stays in broker-spread points. A window with fewer than 4 finite spreads is dropped. Floor 44.0. LOOK_H1=24. LOOK_H4=12. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

Local min_children=8 reprint matched the wait-note identity figures. EURUSD H1 bars 8342. EURUSD n=8318, median 44.0, std 28.398088576177347, IQR 22.0, near-median 0.03750901659052657. XAUUSD H1 bars 8332. XAUUSD n=8308, median 0.0, std 115.4520544074475, IQR 80.0, near-median 0.5451372171401059. Nearly constant did not fire. H4 look=12 finite EURUSD 2148, XAUUSD 2243. H4 rebuild maxdiff 0.

Local screen H1 resample min_children=4. Seed 1223, 20000 pairs. EURUSD H1 bars 8344. EURUSD n=8320, median 44.0, std 28.261721738418544, IQR 22.0, near-median 0.0375. XAUUSD H1 bars 8341. XAUUSD n=8317, median 0.0, std 203.74033912925862, IQR 80.0, near-median 0.5452687267043405. Nearly constant did not fire. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160.

Hold if live maxdiff is 0 versus a sealed or held series, or if |Spearman| ≥0.995, or if pair inversion ≤0.01 or ≥0.99, or a nearly constant level, or neighbor mean abs below 0.20. NAMED_HOLDS []. NEIGHBOR_HOLDS []. REPRINT_HOLDS []. GEOMETRY_HOLDS []. LIVE_MAXDIFF_MEASURED True. SCREEN_OK True.
- Local H1 min_children=8 versus sealed #1225 change-time Spearman 0.000591 / 0.021738, inversion 0.505497 / 0.491042, overlap maxdiff 191.7536231884058 / 1445.9782608695652.
- Versus held quoted-spread level mean abs 53.623536 / 52.052211, Spearman 0.892072 / 0.602526, inversion 0.071580 / 0.209098, overlap maxdiff 191.6485475102203 / 1445.4829416761042.
- Versus sealed half-window min ratio mean abs 51.222243 / 52.401749, overlap maxdiff 189.21178291388213 / 1444.625039242579. Level overlap maxdiff versus that peer is 70.51224234687587 on EURUSD.
- Versus sealed #1227 overlap maxdiff 191.82638888888889 / 1445.6510416666667. Versus sealed #1226 overlap maxdiff 191.99826388888889 / 1445.8819444444443.
- Min_children=8 nearest mean abs is sealed half-window min ratio on EURUSD at 51.22224258534052 and held quoted-spread level on XAUUSD at 52.05221101611434. Both stay at or above 0.20.
- Screen resample min_children=4 nearest mean abs is sealed half-window min ratio on EURUSD at 51.32014732068772 and held quoted-spread level on XAUUSD at 60.368740492961955. Both stay at or above 0.20. Live overlap maxdiff stayed above 0. The smallest finite overlap maxdiff remains 70.51224234687587, EURUSD rolling level versus sealed half-window min ratio.

The monotonic rescale hold did not fire. Highest |Spearman| stayed below 0.995. Standing inversion seed 1223 stayed inside 0.01 and 0.99. The cloud screen is not the desk seal.

Local prescreen hits **2／6**. EURUSD H1 Fail n_is=128 e_is=−0.3104961331983225；Clear n_is=33 e_is=−0.5511434562723582；Both n_is=133 e_is=−0.2973195868374835. XAUUSD H1 Fail n_is=79 e_is=+0.11218552758230758；Clear n_is=10 e_is=+0.28649909548144975, below the n_is≥50 sample gate；Both n_is=82 e_is=+0.14285387664012938. Two cells have n_is≥50 and e_is>0, so the full 24 opened. The local cell counts matched the cloud prescreen figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status：`THICK_EDGE_BQSWRHTF_ZERO_FAMILY_EXHAUSTED` **0／24**. Declared 24. No cell cleared the standing is-stable gate. Best scanned nonpass proxy is 0.0005021095449170207, about 0.0502%/day, on `GBPUSD-BQSWRHTF-H1-BqswrFail-L24-M2-R48-TS48`, n_is=195, e_is=−0.2632605854406253, e_oos=+0.08819161227253706, not admitted, below 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_bqswr_seal_run.log`. Local recheck log `research/evidence/_bqswr_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_broker_quoted_spread_window_range_htf_2026_12_12/`. Local screen finished 2026-12-13 01:16 HKT.

Runner next family, not opened：`none-broker-quoted-spread-window-range-opened-this-tip`. LOOK_H4 stayed 12.
Local seal commit 02f9999329b53f0d3590344035b4762121c678e5. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal.
Do not merge #1225 or #1227. Do not reseal #1225 or #1227.
Held #1223 and held #1219 were not sealed. Half up-count was not sealed.
