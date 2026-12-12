# quote-cross-symbol-participation-share-proxy-shock-htf (Q2GG)

Track-2 non-indicator tip: same-bar traded share of combined traded and peer tick volume.

- Peer tick volume is aligned causally onto the traded clock
- Series = mean over WIN=24 of traded volume / (traded volume + peer volume) on the same bar
- Lead peers used only as the volume counterpart: EURUSD←GBPUSD, GBPUSD←EURUSD, XAUUSD←XAGUSD, XAGUSD←XAUUSD
- Modes: `QcspFail` / `QcspClear` / `QcspBoth`
- Opened after #1028 QCSL PASS_BELOW_0P61 1/24
- #1033 QCSVL is not handed for seal. It is a one-bar peer volume-change lead, the same class as #1028.
- Nearest sealed series it is not: QVRS #994 own-symbol volume rise share. That series counts how often the traded symbol's own volume rose. This series is the traded symbol's share of combined volume with the peer on the same bar.
- Also ≠ QCSL #1028 one-bar peer return lead; ≠ RELVB #785 own-symbol relative volume; ≠ QVTC #1024 volume-time centroid; ≠ cross-breadth #513
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #1028 QCSL sealed PASS_BELOW_0P61 1/24 @ `15cffa86`
- Passer XAUUSD H1 QcslFail ≈0.0287%/day, not admitted
- Best nonpass ≈0.0762%/day, not admitted
