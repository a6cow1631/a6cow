# quote-peer-volume-conditioned-return-proxy-shock-htf (Q2GH)

Track-2 non-indicator tip: traded return split by peer tick volume.

- Peer tick volume is aligned causally onto the traded clock
- Over WIN=24, bars are split by the peer-volume median
- Series = that return difference in basis points
- Peers: EURUSD←GBPUSD, GBPUSD←EURUSD, XAUUSD←XAGUSD, XAGUSD←XAUUSD
- Modes: `QpvcrFail` / `QpvcrClear` / `QpvcrBoth`
- Opened after #1036 QCSP ZERO 0/24
- #1033 stays unsealed
- Nearest sealed series it is not: UVRC #737. That series correlates the traded symbol's own volume with its own return. This series differences traded returns between bars where the peer's volume is high and bars where the peer's volume is low.
- Also ≠ QCSP #1036 same-bar peer volume share; ≠ QCSL #1028 one-bar peer return lead; ≠ QVTC #1024 volume-time centroid
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #1036 QCSP sealed ZERO 0/24 @ `526b5600`
- Best nonpass ≈0.0399%/day, not admitted
