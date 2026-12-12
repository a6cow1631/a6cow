# broker-quoted-spread-change-first-to-mean-htf — Track 1 BQSCFTM

整理時間：2026-12-13 02:34（香港時間 UTC+8）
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
- Spearman rescale cleared. Highest wait-note |Spearman| EURUSD sealed first-to-mean 0.8301728913542633. Desk largest |Spearman| 0.987444, XAUUSD screen-resample rolling level versus sealed #1233 first-to-mean, below 0.995.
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
