# broker-quoted-spread-change-time-htf — Track 1 BQSCT

整理時間：2026-12-13 00:21（香港時間 UTC+8）
Worker：local cache · Exness M5
Branch：`cursor/broker-quoted-spread-change-time-htf-3a4a`
Cloud screen：`THICK_EDGE_BQSCTHTF_PRESCREEN_FAIL` 0／6. Full 24 not opened.
Cloud screen SHA `d04bb95e8af4fa01645445f6a43696a74f419494`. Cloud screen is not the seal.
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
