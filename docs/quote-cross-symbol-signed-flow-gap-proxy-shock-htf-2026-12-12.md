# quote-cross-symbol-signed-flow-gap-proxy-shock-htf (Q2GI)

Track-2 non-indicator tip: traded signed-flow share minus peer signed-flow share.

- Peer high, low, and close are aligned causally onto the traded clock
- Bar signed-flow share = 2 * close location − 1
- Series = mean over WIN=24 of traded signed-flow share minus peer signed-flow share
- Peers: EURUSD←GBPUSD, GBPUSD←EURUSD, XAUUSD←XAGUSD, XAGUSD←XAUUSD
- Modes: `QcsfgFail` / `QcsfgClear` / `QcsfgBoth`
- Opened after #1039 QPVCR ZERO 0/24
- #1033 stays unsealed
- Nearest sealed series it is not: OFI. That series is the traded book's own CLV signed-volume share. This series is the gap between the traded signed-flow share and the peer signed-flow share.
- Also ≠ signed-flow persistence #654; ≠ QPVCR #1039 peer-volume median split of traded return; ≠ QCSP #1036 peer volume share; ≠ QCSL #1028 peer lead
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #1039 QPVCR sealed ZERO 0/24 @ `01ad407b`
- Best nonpass ≈0.0263%/day, not admitted
