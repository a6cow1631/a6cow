# broker-quoted-spread-change-time-htf — Track 1 BQSCT

整理時間：2026-12-13 00:21（香港時間 UTC+8）
Worker：local cache · Exness M5
Branch：`cursor/broker-quoted-spread-change-time-htf-3a4a`
Cloud screen：`THICK_EDGE_BQSCTHTF_PRESCREEN_FAIL` 0／6. Full 24 not opened.
Cloud screen SHA `d04bb95e8af4fa01645445f6a43696a74f419494`. Cloud screen is not the seal.
Local desk seal：`THICK_EDGE_BQSCTHTF_PRESCREEN_FAIL` 0／6. Full 24 stayed closed.
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## Upstream
- #1222 TVACMSC accepted head `b8f88d74921427f8df07c82e79ad7ceb42f13832`
- This tip is built from that accepted head only.
- Not stacked on held #1219 or held #1223.
- Broker quoted-spread level stays held. Tick-volume leftovers stay closed. LOOK_H4 stayed 12.

## Mechanism
- Live series：event-weighted mean index of look-window broker-spread changes, divided by look−1.
- A change event is a bar whose resampled broker spread differs from the prior bar. A window with no change event is dropped.
- Floor 0.50, near the EURUSD median 0.50.
- Generated level matches the probe series, maxdiff 0, at min_children=8 and min_children=4.
- Geometry assert GEOM_OK. Modes BqsctFail / BqsctClear / BqsctBoth.

## Gates
- Identity cleared. EURUSD H1 n=8296 median 0.5 std 0.2809209392798577 IQR 0.43478260869565216 near-median 0.07943587270973963. XAUUSD H1 n=3813 median 0.5 std 0.24668995283084644 IQR 0.3521739130434782 near-median 0.04222397062680304. Rebuild maxdiff 0.
- Geometry cleared. H4 look=12 finite EURUSD 2148, XAUUSD 1171.
- Neighbor cleared. Nearest mean abs EURUSD lag-4 0.2458587529542504, XAUUSD lag-3 0.21321096027089484.
- Spearman rescale cleared. Live H1 maxdiff versus sealed #1222 ≈0.8848 / 0.7971.
- Source `local_npz_cache_force_fetch_false`.

## Cloud screen
- `THICK_EDGE_BQSCTHTF_PRESCREEN_FAIL` 0/6. Full 24 stayed closed.
- EURUSD H1 Fail n_is=197 e_is=−0.1359; Clear n_is=19 e_is=−0.6858; Both n_is=197 e_is=−0.1359.
- XAUUSD H1 Fail n_is=54 e_is=−0.1300; Clear n_is=11 e_is=+0.3719, below the n_is≥50 prescreen sample gate; Both n_is=54 e_is=−0.1300.
- Best positive OOS proxy ≈0.0213%/day on `EURUSD-BQSCTHTF-H1-BqsctFail-L24-M2-R48-TS48`, not admitted, below 0.611%/day.
- ENABLE=false. ALLOW_SEND=false. Claimable stays 0.2782.
Cloud screen is not the seal. Do not treat the cloud PRESCREEN_FAIL 0/6 as the seal.
Do not merge. Do not reseal #1222. Do not seal held #1223 or held #1219.

## Local screen
Local desk seal on DESKTOP-PKSLKH3. Cloud screen is not the seal.
Identity, near-constant, geometry, neighbor, Spearman rescale, desk inversion, and live H1 maxdiff recheck cleared before the screen. Geometry assert GEOM_OK. Strategy calls `compute_bqsct_z_level(bars, look)`. Live series matches the written rebuild and the handoff probe, maxdiff 0 at min_children=8 and at screen min_children=4. The level is the event-weighted mean index of look-window broker-spread changes, divided by look−1. A window with no spread-change event is dropped. Floor 0.50. LOOK_H1=24. LOOK_H4=12. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

Local min_children=8 reprint matched the handoff identity figures. EURUSD H1 bars 8342. EURUSD n=8296, median 0.5, std 0.2809209392798577, IQR 0.43478260869565216, near-median 0.07943587270973963. XAUUSD H1 bars 8332. XAUUSD n=3813, median 0.5, std 0.24668995283084644, IQR 0.3521739130434782, near-median 0.04222397062680304. The remesured XAUUSD count matches the handoff. The thinner XAUUSD sample did not fire a standing gate. Nearly constant did not fire. H4 look=12 finite EURUSD 2148, XAUUSD 1171. H4 rebuild maxdiff 0.

Local screen H1 resample min_children=4. Seed 1225, 20000 pairs. EURUSD H1 bars 8344. EURUSD n=8320, median 0.5, std 0.2808244943728602, IQR 0.43478260869565216, near-median 0.07956730769230769. XAUUSD H1 bars 8341. XAUUSD n=3816, median 0.5, std 0.2468477394807997, IQR 0.3521739130434782, near-median 0.041928721174004195. Nearly constant did not fire. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160.

Hold if live maxdiff is 0 versus a sealed series, or if |Spearman| ≥0.995, or if pair inversion ≤0.01 or ≥0.99, or a nearly constant level, or neighbor mean abs below 0.20. NAMED_HOLDS []. NEIGHBOR_HOLDS []. REPRINT_HOLDS []. GEOMETRY_HOLDS []. LIVE_MAXDIFF_MEASURED True. SCREEN_OK True.
- Local H1 min_children=8 versus sealed #1222 mid-step Spearman ≈0.005854 / −0.008922, inversion ≈0.503708 / 0.505203, maxdiff ≈0.884769 / 0.797065.
- Versus held broker quoted-spread level mean abs ≈0.239568 / 0.205474, Spearman ≈−0.007672 / 0.008688, inversion ≈0.501170 / 0.497223, maxdiff ≈0.500000 / 0.504167.
- Versus sealed volume-time centroid mean abs ≈0.240667 / 0.205013, Spearman ≈0.006360 / 0.086613, inversion ≈0.496867 / 0.468910, maxdiff ≈0.603454 / 0.551712.
- Versus sealed close-path extreme timing Spearman ≈−0.008596 / 0.028285, maxdiff ≈0.952899 / 0.961957.
- Versus sealed quoted relative spread Spearman ≈0.003315 / 0.035587, maxdiff ≈0.997902 / 0.997541.
- Screen resample min_children=4 nearest mean abs is held broker quoted-spread level on EURUSD at 0.23947267489313173 and sealed volume-time centroid on XAUUSD at 0.20510715791928652. Both stay at or above 0.20.
- Complements stayed inside the gates. Closest absolute Spearman on the measured peers is sealed late-share on XAUUSD at 0.092708. Pair inversion stayed between 0.466474 and 0.533526. Live maxdiff stayed above 0. The smallest measured maxdiff is 0.497428.

The monotonic rescale hold did not fire. Seed-1225 inversion is the desk inversion. The cloud inversion figures are not the desk seal.

Local prescreen hits **0／6**. EURUSD H1 Fail n_is=197 e_is=−0.1358508543798371；Clear n_is=19 e_is=−0.6858352673880431；Both n_is=197 e_is=−0.1358508543798371. XAUUSD H1 Fail n_is=54 e_is=−0.13003302365750138；Clear n_is=11 e_is=+0.3719196917619577, below the n_is≥50 sample gate；Both n_is=54 e_is=−0.13003302365750138. No cell has n_is≥50 and e_is>0, so the full 24 stayed closed. The local cell counts matched the cloud prescreen figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status：`THICK_EDGE_BQSCTHTF_PRESCREEN_FAIL` **0／6**. Declared 24. Best scanned nonpass proxy is about 0.0213%/day on `EURUSD-BQSCTHTF-H1-BqsctFail-L24-M2-R48-TS48`, n_is=197, e_is=−0.1358508543798371, e_oos=+0.03403532238976583, proxy 0.00021263752244188877, not admitted, below 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. GBPUSD and XAGUSD were not scanned because the prescreen stayed closed. Local log `research/evidence/_bqsct_seal_run.log`. Local recheck log `research/evidence/_bqsct_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_broker_quoted_spread_change_time_htf_2026_12_12/`. Local screen finished 2026-12-13 00:25 HKT.

Runner next family, not opened：`none-broker-quoted-spread-change-time-opened-this-tip`. Broker quoted-spread level stays held. Tick-volume leftovers stay closed. LOOK_H4 stayed 12.
Local seal commit 4201312f9a6e4b6537f3a08eeb132c197df58400. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal.
Do not merge #1223, #1222, #1219, or any earlier PR.
Do not reseal #1222.
Held #1223 and held #1219 were not sealed.
