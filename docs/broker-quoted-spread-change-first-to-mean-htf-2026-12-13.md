# broker-quoted-spread-change-first-to-mean-htf — Track 1 BQSCFTM

整理時間：2026-12-13 02:44（香港時間 UTC+8）
Worker：local cache · Exness M5
Branch：`cursor/broker-quoted-spread-change-first-to-mean-htf-3a4a`
Cloud screen：`THICK_EDGE_BQSCFTMHTF_ZERO_FAMILY_EXHAUSTED` 0／24. Prescreen hits 2／6, full 24 opened.
Cloud screen SHA `815ab01dbf2b6bb9bc8a6bb81a0027d72b98469d`. Cloud screen is not the seal.
The following commit records this SHA. The screen commit is not moved.
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## Upstream
- Accepted #1235 head `6a707cb18090626122281975d08bdd643e2137dc`
- This tip is built from that accepted head only.
- Not stacked on held #1219 or held #1223.
- Desk live H1 maxdiff accepted. HOLD false. Smallest finite overlap maxdiff 19.63443538647343, not 0.
- LOOK_H1 stayed 24. LOOK_H4 stayed 12.

## Mechanism
- Live series：inside the look window, the change series is the absolute first difference of the resampled broker spread. The level is the first absolute change in that window minus the mean of the finite absolute changes in the same window. The level stays in broker-spread points.
- A window is dropped when either of the first two spreads is not finite, or when fewer than 4 finite absolute changes remain.
- Floor -3.4782608695652173, the EURUSD H1 median of the frozen wait-note series.
- Generated level matches the probe series, maxdiff 0, at min_children=8 and min_children=4.
- Geometry assert GEOM_OK. Modes BqscftmFail / BqscftmClear / BqscftmBoth.
- Not sealed change last-to-mean. Not sealed first-to-mean. Not sealed last-to-mean. Not sealed window range.

## Gates
- Identity cleared. EURUSD H1 n=8318 median -3.4782608695652173 std 16.962853351219312 IQR 1.652173913043478 near-median 0.3176244289492666. XAUUSD H1 n=8308 median 0.0 std 33.0458136695375 IQR 3.4782608695652173 near-median 0.5451372171401059. Rebuild maxdiff 0.
- Geometry cleared. H4 look=12 finite EURUSD 2148, XAUUSD 2243.
- Neighbor cleared. Wait-note nearest sealed first-to-mean mean abs 4.584721539807157 EURUSD and 7.1104435745536 XAUUSD. Desk nearest raw mean abs is the same sealed first-to-mean pair.
- Spearman rescale cleared. Highest wait-note |Spearman| EURUSD sealed first-to-mean 0.845342. Desk largest |Spearman| 0.987444, XAUUSD screen-resample rolling level versus sealed #1233 first-to-mean, below 0.995.
- Live H1 maxdiff accepted. Smallest finite overlap maxdiff 19.63443538647343, EURUSD rolling level versus sealed #1235 change last-to-mean.
- Source `local_npz_cache_force_fetch_false`.

## Cloud screen
- Prescreen hits 2／6. Full 24 opened. `THICK_EDGE_BQSCFTMHTF_ZERO_FAMILY_EXHAUSTED` 0／24.
- EURUSD H1 Fail n_is=220 e_is=−0.22993861063757526; Clear n_is=18 e_is=+0.42799904026194396, below the n_is≥50 prescreen sample gate; Both n_is=220 e_is=−0.22993861063757526.
- XAUUSD H1 Fail n_is=73 e_is=+0.18821212601189657; Clear n_is=10 e_is=+0.15045373516276878, below the n_is≥50 prescreen sample gate; Both n_is=74 e_is=+0.17148566127069223.
- Best positive OOS proxy ≈0.0361%/day on `XAGUSD-BQSCFTMHTF-H1-BqscftmFail-L24-M2-R48-TS48`, not admitted, below 0.611%/day.
- ENABLE=false. ALLOW_SEND=false. Claimable stays 0.2782.
Cloud screen is not the seal. Do not treat the cloud ZERO_FAMILY_EXHAUSTED 0／24 as the seal.
Do not merge #1235 or #1233. Do not reseal. Do not seal held #1223 or held #1219.

Runner next family, not opened：`none-broker-quoted-spread-change-first-to-mean-opened-this-tip`. LOOK_H4 stayed 12.
Cloud screen commit 815ab01dbf2b6bb9bc8a6bb81a0027d72b98469d. The following commit records this SHA. The screen commit is not moved.
Do not merge. Cloud screen is not the seal.
Do not merge #1235 or #1233.

## Local screen

Local desk seal on DESKTOP-PKSLKH3. Cloud screen is not the seal.
Identity, near-constant, geometry, neighbor, Spearman rescale, desk inversion, locked H4 look=12, and live H1 maxdiff recheck cleared before the screen. Geometry assert GEOM_OK. Strategy calls `compute_bqscftm_z_level(bars, look)`. Live series matches the written rebuild, maxdiff 0, at min_children=8 and at screen min_children=4. Inside the look window, the change series is the absolute first difference of the resampled broker spread. The level is the first absolute change in that window minus the mean of the finite absolute changes in the same window. The level stays in broker-spread points. A window is dropped when either of the first two spreads is not finite, or when fewer than 4 finite absolute changes remain. Floor -3.4782608695652173. LOOK_H1=24. LOOK_H4=12. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

Local min_children=8 reprint matched the wait-note identity figures. EURUSD H1 bars 8342. EURUSD n=8318, median -3.4782608695652173, std 16.962853351219312, IQR 1.652173913043478, near-median 0.3176244289492666. XAUUSD H1 bars 8332. XAUUSD n=8308, median 0.0, std 33.0458136695375, IQR 3.4782608695652173, near-median 0.5451372171401059. Nearly constant did not fire. H4 look=12 finite EURUSD 2148, XAUUSD 2243. H4 rebuild maxdiff 0.

Local screen H1 resample min_children=4. Seed 1223, 20000 pairs. EURUSD H1 bars 8344. EURUSD n=8320, median -3.4782608695652173, std 16.97169682429293, IQR 1.652173913043478, near-median 0.3200721153846154. XAUUSD H1 bars 8341. XAUUSD n=8317, median 0.0, std 57.530057950414275, IQR 3.4782608695652173, near-median 0.5452687267043405. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160. Nearly constant did not fire.

Hold if live maxdiff is 0 versus a sealed or held series, or if |Spearman| ≥0.995, or if pair inversion ≤0.01 or ≥0.99, or a nearly constant level, or neighbor mean abs below 0.20. REPRINT_COUNT 0. IDENTITY_HOLD False. GEOMETRY_HOLD False. RESCALE_COUNT 0. NEIGHBOR_COUNT 0. LIVE_MAXDIFF_MEASURED True. SCREEN_OK True.
- Highest measured absolute Spearman is 0.987444, XAUUSD screen-resample rolling level versus sealed #1233 first-to-mean, inversion 0.035325, usable 16617. Absolute Spearman stayed below 0.995.
- Highest measured inversion is 0.881335, EURUSD screen-resample raw versus sealed #1228 window range. Lowest measured inversion is 0.035325, the same XAUUSD screen-resample rolling level pair, usable 16617. Pair inversion stayed inside 0.01 and 0.99.
- Min_children=8 nearest mean abs is sealed #1233 first-to-mean on EURUSD at 4.584721539807157 and on XAUUSD at 7.1104435745536. Both stay at or above 0.20.
- Screen resample min_children=4 nearest mean abs is sealed #1233 first-to-mean on EURUSD at 4.593060636148272 and on XAUUSD at 7.801834203734973. Both stay at or above 0.20.
- Smallest finite overlap maxdiff remains 19.63443538647343, EURUSD rolling level versus sealed #1235 change last-to-mean. That figure is not 0. The accepted wait-note rematch of that pair is 19.63443538647343.

The monotonic rescale hold did not fire. The cloud screen is not the desk seal.

Local prescreen hits **2/6**. EURUSD H1 Fail n_is=220 e_is=-0.22993861063757526; Clear n_is=18 e_is=+0.42799904026194396, below the n_is≥50 sample gate; Both n_is=220 e_is=-0.22993861063757526. XAUUSD H1 Fail n_is=73 e_is=+0.18821212601189657; Clear n_is=10 e_is=+0.15045373516276878, below the n_is≥50 sample gate; Both n_is=74 e_is=+0.17148566127069223. Hits are XAUUSD Fail and XAUUSD Both, so the full 24 opened. The local cell counts matched the cloud figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status: `THICK_EDGE_BQSCFTMHTF_ZERO_FAMILY_EXHAUSTED` **0/24**. Declared 24. Best positive OOS proxy is 0.0003605339893297876, about 0.0361%/day, on `XAGUSD-BQSCFTMHTF-H1-BqscftmFail-L24-M2-R48-TS48`, n_is=159, e_is=-0.06949212132803789, e_oos=0.47497271607111224, not admitted, below 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_bqscftm_seal_run.log`. Local recheck log `research/evidence/_bqscftm_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_broker_quoted_spread_change_first_to_mean_htf_2026_12_12/`. Local screen finished 2026-12-13 02:44 HKT.

Runner next family, not opened: `none-broker-quoted-spread-change-first-to-mean-opened-this-tip`. LOOK_H4 stayed 12.
Cloud screen commit `815ab01dbf2b6bb9bc8a6bb81a0027d72b98469d`. The following commit records the local seal SHA. The screen commit is not moved.
Local seal commit `ad4da4afb18f076064f186aa19c30d8892895aae`. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal.
Do not merge #1235 or #1236.
Do not reseal #1236, #1235, or #1234.
