# quote-volume-direction-range-gap-proxy-shock-htf (Q2GN)

Track-2 non-indicator tip: range gap between volume-up bars and volume-down bars.

- Relative range = (high − low) / mid
- Volume-up bar: tick volume exceeds the prior bar. Volume-down bar: tick volume is below the prior bar
- Series = 10000 × (mean relative range on volume-up bars − mean relative range on volume-down bars) over WIN=24
- Skip a bar whose tick volume is unchanged. Require at least 4 bars on each side
- Modes: `QvdrgFail` / `QvdrgClear` / `QvdrgBoth`
- Opened after #1058 QRCPVC ZERO 0/24
- Not another range-change per volume-change ratio
- Not a volume-rise range-contraction share
- #1033 stays unsealed
- Nearest sealed series it is not: QRCPVC #1058 range change per volume change. That series is the mean of each bar's range step divided by its volume step. This series is the gap between the average range on volume-up bars and the average range on volume-down bars. It ignores the size of the volume change.
- Also ≠ QVRRC #1055 volume-rise range-contraction share; ≠ QRCVS #962 range-change volume share; ≠ RVOLC #771 range-volume cross-correlation; ≠ QVRS #994 volume-rise share; ≠ QVPR #970 volume per range
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #1058 QRCPVC sealed ZERO 0/24 @ `f5e2f80f`
- Best nonpass ≈0.0915%/day, not admitted
