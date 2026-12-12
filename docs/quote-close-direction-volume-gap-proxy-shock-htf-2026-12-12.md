# quote-close-direction-volume-gap-proxy-shock-htf (Q2GP)

Track-2 non-indicator tip: volume gap between close-up bars and close-down bars.

- Close-up bar: close exceeds the prior close. Close-down bar: close is below the prior close
- Series = 100 × (mean tick volume on close-up bars − mean tick volume on close-down bars) / the mean of those two averages, over WIN=24
- Skip a bar whose close is unchanged. Require at least 4 bars on each side
- Modes: `QcdvgFail` / `QcdvgClear` / `QcdvgBoth`
- Opened after #1060 QRDRVG ZERO 0/24
- Not another range-direction volume gap
- Not a volume-direction range gap
- #1033 stays unsealed
- Nearest sealed series it is not: QRDRVG #1060 range-direction volume gap. That series splits bars by whether range expanded or contracted, then compares average volume. This series splits bars by whether the close rose or fell. Range direction and close direction are different bar labels.
- Also ≠ QVDRG #1059 volume-direction range gap; ≠ IPP signed volume share, which signs volume by close location inside the bar; ≠ QRCVS #962; ≠ QRCPVC #1058; ≠ QVRRC #1055; ≠ RVOLC #771
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #1060 QRDRVG sealed ZERO 0/24 @ `739fe58b`
- Best nonpass ≈0.1715%/day, not admitted
- Geom: early ≈31.94, late ≈−0.16; vs QRDRVG mean abs ≈15.73 corr ≈−0.011; vs QVDRG mean abs ≈15.57 corr ≈0.056; vs QRCVS mean abs ≈15.67 corr ≈0.000; vs QRCPVC mean abs ≈15.54 corr ≈−0.048; vs RVOLC mean abs ≈15.55 corr ≈0.001
