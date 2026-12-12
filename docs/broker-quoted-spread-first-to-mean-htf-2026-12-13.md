# broker-quoted-spread-first-to-mean-htf — Track 1 BQSFTM

整理時間：2026-12-13 01:57（香港時間 UTC+8）
Worker：local cache · Exness M5
Branch：`cursor/broker-quoted-spread-first-to-mean-htf-3a4a`
Cloud screen：`THICK_EDGE_BQSFTMHTF_PRESCREEN_FAIL` 0／6. Prescreen hits 0／6, full 24 not opened.
Cloud screen SHA `e459708a7d17bf131c5c973b952ae870a9449622`. Cloud screen is not the seal.
Local desk seal：`THICK_EDGE_BQSFTMHTF_PRESCREEN_FAIL` 0／6. Prescreen hits 0／6, full 24 not opened.
The following commit records this SHA. The screen commit is not moved.
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## Upstream
- Accepted #1231 head `4e0aa070bdf2e8fbc57098d6b70c77f558459f63`
- This tip is built from that accepted head only.
- Not stacked on held #1219 or held #1223.
- Desk live H1 maxdiff accepted. HOLD false. Smallest finite overlap maxdiff 45.093026620370374, not 0.
- LOOK_H1 stayed 24. LOOK_H4 stayed 12.

## Mechanism
- Live series：inside the look window, the first resampled broker spread of that window minus the mean of the finite spreads in that same window. The level stays in broker-spread points.
- A window is dropped when the first spread is not finite, or when fewer than 4 finite spreads remain.
- Floor -1.75, the EURUSD H1 median of the frozen wait-note series.
- Generated level matches the probe series, maxdiff 0, at min_children=8 and min_children=4.
- Geometry assert GEOM_OK. Modes BqsftmFail / BqsftmClear / BqsftmBoth.
- Not sealed last-to-mean. Not sealed window range. Not held quoted-spread level.

## Gates
- Identity cleared. EURUSD H1 n=8318 median -1.75 std 13.212873541928134 IQR 0.875 near-median 0.02224092329886992. XAUUSD H1 n=8308 median 0.0 std 29.378707767437227 IQR 0.8333333333333428 near-median 0.5454983148772268. Rebuild maxdiff 0.
- Geometry cleared. H4 look=12 finite EURUSD 2148, XAUUSD 2243.
- Neighbor cleared. Worker nearest sealed tick-volume abs-change stay-run mean abs 4.783776831759427 EURUSD and 7.157625268222355 XAUUSD. Desk nearest raw mean abs 4.778519320185986 EURUSD versus sealed #1221 and 7.1336583995505265 XAUUSD versus sealed #1218.
- Spearman rescale cleared. Largest |Spearman| 0.973195.
- Live H1 maxdiff accepted. Smallest finite overlap maxdiff 45.093026620370374, EURUSD rolling level versus sealed #1231 last-to-mean.
- Source `local_npz_cache_force_fetch_false`.

## Cloud screen
- Prescreen hits 0／6. Full 24 not opened. `THICK_EDGE_BQSFTMHTF_PRESCREEN_FAIL` 0／6.
- EURUSD H1 Fail n_is=5 e_is=−0.5600000000000079; Clear n_is=4 e_is=+1.0944603602366416; Both n_is=6 e_is=−0.16000000000000233.
- XAUUSD H1 Fail n_is=25 e_is=−0.03106158834498736; Clear n_is=8 e_is=−0.2605782423846067; Both n_is=25 e_is=+0.019018476409176328.
- No cell has n_is≥50 and e_is>0, so the full 24 stayed closed.
- Best positive OOS proxy ≈0.0485%/day on `XAUUSD-BQSFTMHTF-H1-BqsftmClear-L24-M2-R48-TS48`, not admitted, below 0.611%/day.
- ENABLE=false. ALLOW_SEND=false. Claimable stays 0.2782.
Cloud screen is not the seal. Do not treat the cloud PRESCREEN_FAIL 0／6 as the seal.
Do not merge #1231 or #1232. Do not reseal. Do not seal held #1223 or held #1219.

Runner next family, not opened：`none-broker-quoted-spread-first-to-mean-opened-this-tip`. LOOK_H4 stayed 12.
Cloud screen commit e459708a7d17bf131c5c973b952ae870a9449622. The following commit records this SHA. The screen commit is not moved.
Do not merge. Cloud screen is not the seal.
Do not merge #1231 or #1232.
## Local screen
Local desk seal on DESKTOP-PKSLKH3. Cloud screen is not the seal.
Identity, near-constant, geometry, neighbor, Spearman rescale, desk inversion, locked H4 look=12, and live H1 maxdiff recheck cleared before the screen. Geometry assert GEOM_OK. Strategy calls `compute_bqsftm_z_level(bars, look)`. Live series matches the written rebuild, maxdiff 0, at min_children=8 and at screen min_children=4. Inside the look window, the level is the first resampled broker spread of that window minus the mean of the finite spreads in that same window. The level stays in broker-spread points. A window is dropped when the first spread is not finite, or when fewer than 4 finite spreads remain. Floor -1.75. LOOK_H1=24. LOOK_H4=12. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

Local min_children=8 reprint matched the wait-note identity figures. EURUSD H1 bars 8342. EURUSD n=8318, median -1.75, std 13.212873541928134, IQR 0.875, near-median 0.02224092329886992. XAUUSD H1 bars 8332. XAUUSD n=8308, median 0.0, std 29.378707767437227, IQR 0.8333333333333428, near-median 0.5454983148772268. Nearly constant did not fire. H4 look=12 finite EURUSD 2148, XAUUSD 2243. H4 rebuild maxdiff 0.

Local screen H1 resample min_children=4. Seed 1223, 20000 pairs. EURUSD H1 bars 8344. EURUSD n=8320, median -1.75, std 13.218276750239266, IQR 0.875, near-median 0.022235576923076924. XAUUSD H1 bars 8341. XAUUSD n=8317, median 0.0, std 45.112770193857735, IQR 0.8333333333333428, near-median 0.5456294336900325. Nearly constant did not fire. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160.

Hold if live maxdiff is 0 versus a sealed or held series, or if |Spearman| ≥0.995, or if pair inversion ≤0.01 or ≥0.99, or a nearly constant level, or neighbor mean abs below 0.20. REPRINT_COUNT 0. IDENTITY_HOLD False. GEOMETRY_HOLD False. RESCALE_COUNT 0. NEIGHBOR_COUNT 0. LIVE_MAXDIFF_MEASURED True. SCREEN_OK True.
- Highest measured absolute Spearman is 0.973195, XAUUSD screen-resample rolling level versus sealed #1231 last-to-mean, inversion 0.063482, usable 16619. Absolute Spearman stayed below 0.995.
- Highest measured inversion is 0.931737, EURUSD screen resample versus sealed #1228 window range. Lowest measured inversion is 0.063482, XAUUSD screen-resample rolling level versus sealed last-to-mean. Pair inversion stayed inside 0.01 and 0.99.
- Min_children=8 nearest mean abs is sealed #1221 on EURUSD at 4.778519320185986 and sealed #1218 on XAUUSD at 7.1336583995505265. Both stay at or above 0.20. Wait-note nearest sealed tick-volume abs-change stay-run mean abs stays 4.783776831759427 EURUSD and 7.157625268222355 XAUUSD.
- Screen resample min_children=4 nearest mean abs is sealed #1221 on EURUSD at 4.786827763084074 and sealed #1218 on XAUUSD at 7.857265985167368. Both stay at or above 0.20.
- Smallest finite overlap maxdiff remains 45.093026620370374, EURUSD rolling level versus sealed #1231 last-to-mean. That figure is not 0.

The monotonic rescale hold did not fire. The cloud screen is not the desk seal.

Local prescreen hits **0／6**. EURUSD H1 Fail n_is=5 e_is=−0.5600000000000079; Clear n_is=4 e_is=+1.0944603602366416; Both n_is=6 e_is=−0.16000000000000233. XAUUSD H1 Fail n_is=25 e_is=−0.03106158834498736; Clear n_is=8 e_is=−0.2605782423846067; Both n_is=25 e_is=+0.019018476409176328. No cell has n_is≥50 and e_is>0, so the full 24 stayed closed. The local cell counts matched the cloud prescreen figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status：`THICK_EDGE_BQSFTMHTF_PRESCREEN_FAIL` **0／6**. Declared 24. Full 24 not opened. Best positive OOS proxy is 0.00048504036128680235, about 0.0485%/day, on `XAUUSD-BQSFTMHTF-H1-BqsftmClear-L24-M2-R48-TS48`, n_is=8, e_is=−0.2605782423846067, e_oos=+0.5184710945213268, not admitted, below 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_bqsftm_seal_run.log`. Local recheck log `research/evidence/_bqsftm_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_broker_quoted_spread_first_to_mean_htf_2026_12_12/`. Local screen finished 2026-12-13 01:56 HKT.

Runner next family, not opened：`none-broker-quoted-spread-first-to-mean-opened-this-tip`. LOOK_H4 stayed 12.
Local seal commit ab6a4212f6b9e7543a9514c5ede17b0e0afa8605. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal.
Do not merge #1231 or #1232. Do not reseal #1231 or #1232.
Held #1223 and held #1219 were not sealed.
