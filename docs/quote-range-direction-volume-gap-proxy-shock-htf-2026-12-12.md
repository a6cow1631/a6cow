# quote-range-direction-volume-gap-proxy-shock-htf (Q2GO)

Track-2 non-indicator tip: volume gap between range-expansion bars and range-contraction bars.

- Range = high − low
- Range-expansion bar: range exceeds the prior bar. Range-contraction bar: range is below the prior bar
- Series = 100 × (mean tick volume on range-expansion bars − mean tick volume on range-contraction bars) / the mean of those two averages, over WIN=24
- Skip a bar whose range is unchanged. Require at least 4 bars on each side
- Modes: `QrdrvgFail` / `QrdrvgClear` / `QrdrvgBoth`
- Opened after #1059 QVDRG PASS_BELOW 1/24
- Not another volume-direction range gap
- Not a range-change per volume-change ratio
- #1033 stays unsealed
- Nearest sealed series it is not: QRCVS #962 range-change volume share. That series is the signed share of window volume sitting on range-expanding versus range-contracting bars. This series is the gap between the average volume on those two sets of bars. A more numerous side can hold more total volume while the other side has the higher average volume.
- Also ≠ QVDRG #1059 volume-direction range gap, which splits by volume direction and compares range; ≠ QRCPVC #1058 range change per volume change; ≠ QVRRC #1055 volume-rise range-contraction share; ≠ RVOLC #771 range-volume cross-correlation; ≠ QVPR #970 volume per range
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #1059 QVDRG sealed PASS_BELOW 1/24 @ `fa4e032f`
- Passer XAUUSD H4 QvdrgFail ≈0.0281%/day, not admitted
- Geom: early ≈11.02, late ≈0.60; vs QVDRG mean abs ≈12.45 corr ≈−0.321; vs QRCVS mean abs ≈8.47 corr ≈0.639; vs QRCPVC mean abs ≈13.40 corr ≈0.705; vs QVRRC mean abs ≈8.05 corr ≈0.243; vs RVOLC mean abs ≈8.34 corr ≈0.510
