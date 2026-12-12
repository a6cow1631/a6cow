# quote-volume-time-centroid-proxy-shock-htf (Q2GD)

Track-2 non-indicator tip: volume-weighted time centroid inside the window.

- Series = volume-weighted bar index / (WIN − 1) over WIN=24
- 0 means the tick-volume mass sits on the oldest bar of the window
- 1 means the tick-volume mass sits on the newest bar of the window
- Modes: `QvtcFail` / `QvtcClear` / `QvtcBoth`
- Opened after #1019 QESI ZERO 0/24
- Left the consecutive high/low/open/close/body/range/step layer
- Nearest sealed series it is not: QVRS #994 volume rise share. Rise share counts how often volume rose. The centroid records where the volume mass sits in the window.
- Also ≠ QVPS #991 peak spacing; ≠ QVSK #972 volume skew; ≠ QVHR #975 clock-hour resultant; ≠ QESI #1019 extreme step imbalance
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #1019 QESI sealed ZERO 0/24 @ `d18707db` (best nonpass proxy ≈0.0439%/day, not admitted)
