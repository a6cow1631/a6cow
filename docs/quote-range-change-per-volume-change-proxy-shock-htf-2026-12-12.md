# quote-range-change-per-volume-change-proxy-shock-htf (Q2GM)

Track-2 non-indicator tip: mean range change per unit volume change.

- Range step = (range − prior range) / prior range
- Volume step = (tick volume − prior tick volume) / prior tick volume
- Bar value = range step / volume step, clipped to [-8, 8], when the absolute volume step is at least 0.05
- Series = mean of those bar values over WIN=24
- Modes: `QrcpvcFail` / `QrcpvcClear` / `QrcpvcBoth`
- Opened after #1055 QVRRC ZERO 0/24
- Not another volume-rise and range-contraction joint share
- Not a peer-range comparison
- #1033 stays unsealed
- Nearest sealed series it is not: QVRRC #1055 volume-rise range-contraction share. That series is the share of bars where tick volume rose and the range contracted. This series is the mean size of the range change per unit volume change, and it uses expansion, contraction, volume rises, and volume falls.
- Also ≠ QRCVS #962 range-change volume share; ≠ RVOLC #771 range-volume cross-correlation; ≠ QRSR #1005 range-step ratio; ≠ QVPR #970 volume per range; ≠ QVRS #994 volume-rise share
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #1055 QVRRC sealed ZERO 0/24 @ `8ac3fc4c`
- Best nonpass ≈0.0409%/day, not admitted
