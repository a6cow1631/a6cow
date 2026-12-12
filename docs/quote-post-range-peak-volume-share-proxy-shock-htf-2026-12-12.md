# quote-post-range-peak-volume-share-proxy-shock-htf (Q2GQ)

Track-2 non-indicator tip: tick-volume share printed after the widest bar.

- Range = high − low. The range peak is the earliest bar in the window with the largest range
- Series = 100 × tick volume strictly after that peak / window tick volume, over WIN=24
- The peak bar itself is excluded from the numerator
- Modes: `QprpvsFail` / `QprpvsClear` / `QprpvsBoth`
- Opened after #1061 QCDVG ZERO 0/24
- Not a direction-gap template. Not a mean-volume or mean-range gap split by close, open, high, low, range, or volume direction
- Not a rename of #920–#1061
- #1033 stays unsealed
- Nearest sealed series it is not: QVTC #1024 volume-time centroid. That series is the volume-weighted bar index inside the window. This series is the share of volume that prints after the widest bar, so the same volume path gives a different value when the range peak moves.
- Also ≠ QLRS #997 late-range share, which splits range by window half and does not use volume
- Also ≠ QVPS #991 volume-peak spacing
- Also ≠ QCDVG #1061, QRDRVG #1060, QVDRG #1059
- Also ≠ QEBVS extreme-bar volume share, which is the volume on the widest bar itself
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #1061 QCDVG sealed ZERO 0/24 @ `47568abf`
- Best nonpass ≈0.0260%/day, not admitted
- Geom: early ≈60.58, late ≈38.03; vs QVTC mean abs ≈47.20 corr ≈0.151; vs QLRS mean abs ≈47.20 corr ≈−0.693; vs QVPS mean abs ≈47.57 corr ≈−0.225; vs QCDVG mean abs ≈50.25 corr ≈−0.015
