# broker-quoted-spread-first-to-mean-htf — Track 1 BQSFTM

整理時間：2026-12-13 01:51（香港時間 UTC+8）
Worker：local cache · Exness M5
Branch：`cursor/broker-quoted-spread-first-to-mean-htf-3a4a`
Cloud screen：`THICK_EDGE_BQSFTMHTF_PRESCREEN_FAIL` 0／6. Prescreen hits 0／6, full 24 not opened.
Cloud screen SHA `e459708a7d17bf131c5c973b952ae870a9449622`. Cloud screen is not the seal.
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
Held #1223 and held #1219 were not sealed.
