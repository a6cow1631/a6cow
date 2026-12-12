# broker-quoted-spread-last-to-mean-htf — Track 1 BQSLTM

整理時間：2026-12-13 01:28（香港時間 UTC+8）
Worker：local cache · Exness M5
Branch：`cursor/broker-quoted-spread-last-to-mean-htf-3a4a`
Cloud screen：`THICK_EDGE_BQSLTMHTF_PRESCREEN_FAIL` 0／6. Prescreen hits 0／6, full 24 not opened.
Cloud screen SHA `11a4f023a5dce7d46fb5753193fba3138f53ba78`. Cloud screen is not the seal.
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
Held #1223 and held #1219 were not sealed.
