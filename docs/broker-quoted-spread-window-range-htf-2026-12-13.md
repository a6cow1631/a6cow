# broker-quoted-spread-window-range-htf — Track 1 BQSWR

整理時間：2026-12-13 01:11（香港時間 UTC+8）
Worker：local cache · Exness M5
Branch：`cursor/broker-quoted-spread-window-range-htf-3a4a`
Cloud screen：`THICK_EDGE_BQSWRHTF_ZERO_FAMILY_EXHAUSTED` 0／24. Prescreen hits 2／6, full 24 opened.
Cloud screen SHA `49dcdc107efa63859e85643228bed69242ee5ae4`. Cloud screen is not the seal.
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

Evidence source `local_npz_cache_force_fetch_false`. Evidence directory `research/evidence/thick_edge_broker_quoted_spread_window_range_htf_2026_12_12/`.
Runner next family, not opened：`none-broker-quoted-spread-window-range-opened-this-tip`.
Do not merge. Cloud screen is not the seal.
