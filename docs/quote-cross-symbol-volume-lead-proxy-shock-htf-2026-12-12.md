# quote-cross-symbol-volume-lead-proxy-shock-htf (Q2GF)

Track-2 non-indicator tip: the peer volume change leads the traded volume change by one bar.

- Peer tick volume is aligned causally onto the traded clock
- Series = correlation of peer volume change at `k−1` with traded volume change at `k`, over WIN=24
- Lead peers: EURUSD←GBPUSD, GBPUSD←EURUSD, XAUUSD←XAGUSD, XAGUSD←XAUUSD
- Modes: `QcsvlFail` / `QcsvlClear` / `QcsvlBoth`
- Opened after #1028 QCSL PASS_BELOW_0P61 1/24
- Nearest sealed series it is not: QCSL #1028 one-bar peer return lead. That series uses peer and traded returns. This series uses peer and traded volume changes.
- Also ≠ QVTC #1024 volume-time centroid; ≠ QVRS #994 volume rise share; ≠ QESI #1019
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #1028 QCSL sealed PASS_BELOW_0P61 1/24 @ `15cffa86`
- Passer XAUUSD H1 QcslFail ≈0.0287%/day, not admitted
- Best nonpass ≈0.0762%/day, not admitted
