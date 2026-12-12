# broker-quoted-spread-last-to-mean-htf — Track 1 BQSLTM

整理時間：2026-12-13 01:35（香港時間 UTC+8）
Worker：local cache · Exness M5
Branch：`cursor/broker-quoted-spread-last-to-mean-htf-3a4a`
Cloud screen：`THICK_EDGE_BQSLTMHTF_PRESCREEN_FAIL` 0／6. Prescreen hits 0／6, full 24 not opened.
Cloud screen SHA `11a4f023a5dce7d46fb5753193fba3138f53ba78`. Cloud screen is not the seal.
Local desk seal：`THICK_EDGE_BQSLTMHTF_PRESCREEN_FAIL` 0／6. Prescreen hits 0／6, full 24 not opened.
The following commit records this SHA. The screen commit is not moved.
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## Upstream
- Accepted #1228 head `a50d427dd57aed68fda919b0cda203bb610e9382`
- This tip is built from that accepted head only.
- Not stacked on held #1219 or held #1223.
- Desk live H1 maxdiff accepted. HOLD false. Smallest finite overlap maxdiff 65.59027777777777, not 0.
- LOOK_H1 stayed 24. LOOK_H4 stayed 12.

## Mechanism
- Live series：inside the look window, the current finite resampled broker spread minus the mean of the finite spreads in that same window. The level stays in broker-spread points.
- A window is dropped when the current spread is not finite, or when fewer than 4 finite spreads remain.
- Floor -1.75, the EURUSD H1 median of the frozen wait-note series.
- Generated level matches the probe series, maxdiff 0, at min_children=8 and min_children=4.
- Geometry assert GEOM_OK. Modes BqsltmFail / BqsltmClear / BqsltmBoth.

## Gates
- Identity cleared. EURUSD H1 n=8318 median -1.75 std 13.19578264053287 IQR 0.875 near-median 0.02224092329886992. XAUUSD H1 n=8308 median 0.0 std 29.378707767437227 IQR 1.6666666666666572 near-median 0.5453779489648531. Rebuild maxdiff 0.
- Geometry cleared. H4 look=12 finite EURUSD 2148, XAUUSD 2243.
- Neighbor cleared. Worker nearest sealed tick-volume abs-change stay-run mean abs 4.82143129227781 EURUSD and 7.08743022027761 XAUUSD. Desk nearest raw mean abs 4.812981000481001 EURUSD versus sealed #1221 and 7.063287583273135 XAUUSD versus held median-step.
- Spearman rescale cleared. Largest |Spearman| 0.969762.
- Live H1 maxdiff accepted. Smallest finite overlap maxdiff 65.59027777777777, EURUSD rolling level versus sealed #1228 window range.
- Source `local_npz_cache_force_fetch_false`.

## Cloud screen
- Prescreen hits 0／6. Full 24 not opened. `THICK_EDGE_BQSLTMHTF_PRESCREEN_FAIL` 0／6.
- EURUSD H1 Fail n_is=7 e_is=−0.7314285714285865; Clear n_is=4 e_is=+0.3399999999999882; Both n_is=7 e_is=−0.3028571428571555.
- XAUUSD H1 Fail n_is=23 e_is=+0.1915524991064725; Clear n_is=3 e_is=+0.9504537351627707; Both n_is=23 e_is=+0.1915524991064725.
- No cell has n_is≥50 and e_is>0, so the full 24 stayed closed.
- Best positive OOS proxy ≈0.0320%/day on `XAUUSD-BQSLTMHTF-H1-BqsltmFail-L24-M2-R48-TS48`, not admitted, below 0.611%/day.
- ENABLE=false. ALLOW_SEND=false. Claimable stays 0.2782.
Cloud screen is not the seal. Do not treat the cloud PRESCREEN_FAIL 0／6 as the seal.
Do not merge #1228 or #1229. Do not reseal. Do not seal held #1223 or held #1219.

Runner next family, not opened：`none-broker-quoted-spread-last-to-mean-opened-this-tip`. LOOK_H4 stayed 12.
Cloud screen commit 11a4f023a5dce7d46fb5753193fba3138f53ba78. The following commit records this SHA. The screen commit is not moved.
Do not merge. Cloud screen is not the seal.
Do not merge #1228 or #1229.
## Local screen
Local desk seal on DESKTOP-PKSLKH3. Cloud screen is not the seal.
Identity, near-constant, geometry, neighbor, Spearman rescale, desk inversion, locked H4 look=12, and live H1 maxdiff recheck cleared before the screen. Geometry assert GEOM_OK. Strategy calls `compute_bqsltm_z_level(bars, look)`. Live series matches the written rebuild, maxdiff 0, at min_children=8 and at screen min_children=4. Inside the look window, the level is the current finite resampled broker spread minus the mean of the finite spreads in that same window. The level stays in broker-spread points. A window is dropped when the current spread is not finite, or when fewer than 4 finite spreads remain. Floor -1.75. LOOK_H1=24. LOOK_H4=12. ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

Local min_children=8 reprint matched the wait-note identity figures. EURUSD H1 bars 8342. EURUSD n=8318, median -1.75, std 13.19578264053287, IQR 0.875, near-median 0.02224092329886992. XAUUSD H1 bars 8332. XAUUSD n=8308, median 0.0, std 29.378707767437227, IQR 1.6666666666666572, near-median 0.5453779489648531. Nearly constant did not fire. H4 look=12 finite EURUSD 2148, XAUUSD 2243. H4 rebuild maxdiff 0.

Local screen H1 resample min_children=4. Seed 1223, 20000 pairs. EURUSD H1 bars 8344. EURUSD n=8320, median -1.75, std 13.201196732024744, IQR 0.875, near-median 0.022235576923076924. XAUUSD H1 bars 8341. XAUUSD n=8317, median 0.0, std 45.112770193857735, IQR 1.6666666666666572, near-median 0.5455091980281351. Nearly constant did not fire. The local screen printed EURUSD H1 bars=8344 and EURUSD H4 bars=2160.

Hold if live maxdiff is 0 versus a sealed or held series, or if |Spearman| ≥0.995, or if pair inversion ≤0.01 or ≥0.99, or a nearly constant level, or neighbor mean abs below 0.20. NAMED_HOLDS []. NEIGHBOR_HOLDS []. REPRINT_HOLDS []. GEOMETRY_HOLDS []. LIVE_MAXDIFF_MEASURED True. SCREEN_OK True.
- Highest measured absolute Spearman is 0.878486, EURUSD min_children=8 versus sealed #1228 window range, inversion 0.935739, overlap maxdiff 278.6666666666667. Screen resample Spearman versus that peer is -0.878314. Absolute Spearman stayed below 0.995.
- Highest measured inversion is 0.984533, EURUSD screen resample versus held low-time. Lowest measured inversion is 0.187221, XAUUSD min_children=8 versus held high-time. Pair inversion stayed inside 0.01 and 0.99.
- Min_children=8 nearest mean abs is sealed tick-volume abs-change stay-run on EURUSD at 4.82143129227781 and on XAUUSD at 7.08743022027761. Both stay at or above 0.20.
- Screen resample min_children=4 nearest mean abs is sealed tick-volume abs-change stay-run on EURUSD at 4.829741422602547 and on XAUUSD at 7.753268133925462. Both stay at or above 0.20.
- Smallest finite overlap maxdiff remains 65.59027777777777, EURUSD rolling level versus sealed #1228 window range. That figure is not 0.

The monotonic rescale hold did not fire. The cloud screen is not the desk seal.

Local prescreen hits **0／6**. EURUSD H1 Fail n_is=7 e_is=−0.7314285714285865; Clear n_is=4 e_is=+0.3399999999999882; Both n_is=7 e_is=−0.3028571428571555. XAUUSD H1 Fail n_is=23 e_is=+0.1915524991064725; Clear n_is=3 e_is=+0.9504537351627707; Both n_is=23 e_is=+0.1915524991064725. No cell has n_is≥50 and e_is>0, so the full 24 stayed closed. The local cell counts matched the cloud prescreen figures. That match does not make the cloud screen the seal. The local screen used the standing H1 resample min_children=4.

Status：`THICK_EDGE_BQSLTMHTF_PRESCREEN_FAIL` **0／6**. Declared 24. Full 24 not opened. Best positive OOS proxy is 0.0003197268924154461, about 0.0320%/day, on `XAUUSD-BQSLTMHTF-H1-BqsltmFail-L24-M2-R48-TS48`, n_is=23, e_is=+0.1915524991064725, e_oos=+0.42063215312006447, not admitted, below 0.611%/day. No cell cleared 0.611%/day. Claimable stays 0.2782. ENABLE=false. ALLOW_SEND=false. near_0p61_claim=false. success_claim_3y_100x=false.

Evidence source `local_npz_cache_force_fetch_false`. EURUSD `EURUSD_M5_6c37ad6319af.npz` sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12`. XAUUSD `XAUUSD_M5_d9213a8896ae.npz` sha256 `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`. GBPUSD `GBPUSD_M5_60a1e904aba4.npz` sha256 `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a`. XAGUSD `XAGUSD_M5_ca2670432792.npz` sha256 `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27`. Local log `research/evidence/_bqsltm_seal_run.log`. Local recheck log `research/evidence/_bqsltm_seal_recheck.log`. Evidence directory `research/evidence/thick_edge_broker_quoted_spread_last_to_mean_htf_2026_12_12/`. Local screen finished 2026-12-13 01:34 HKT.

Runner next family, not opened：`none-broker-quoted-spread-last-to-mean-opened-this-tip`. LOOK_H4 stayed 12.
Local seal commit 5b465e0ec459a9a21b09dd7cc993a295ff281c12. The following commit records this SHA. The seal commit is not moved.
Do not merge. Cloud screen is not the seal.
Do not merge #1228 or #1229. Do not reseal #1228 or #1229.
Held #1223 and held #1219 were not sealed. First-up-step location maxdiff was not started.
