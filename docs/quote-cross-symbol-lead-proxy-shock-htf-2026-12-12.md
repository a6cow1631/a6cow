# quote-cross-symbol-lead-proxy-shock-htf (Q2GE)

Track-2 non-indicator tip: the peer return leads the traded return by one bar.

- Peer close is aligned causally onto the traded clock
- Series = correlation of peer return at `k−1` with traded return at `k`, over WIN=24
- Lead peers: EURUSD←GBPUSD, GBPUSD←EURUSD, XAUUSD←XAGUSD, XAGUSD←XAUUSD
- Modes: `QcslFail` / `QcslClear` / `QcslBoth`
- Opened after #1024 QVTC PRESCREEN_FAIL 0/6
- Nearest sealed series it is not: cross-breadth #513. Breadth is the simultaneous mean of peer return signs. This series uses the peer return from the prior bar.
- Also ≠ QVTC #1024 volume-time centroid; ≠ traded-symbol return autocorrelation; ≠ QESI #1019
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #1024 QVTC sealed PRESCREEN_FAIL 0/6 @ `b4f58b46` (best nonpass proxy ≈0.1523%/day, not admitted)
- All six prescreen cells had e_is≤0
