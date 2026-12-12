# quote-cross-symbol-range-dominance-proxy-shock-htf (Q2GJ)

Track-2 non-indicator tip: share of bars where peer relative range exceeds traded relative range.

- Peer high and low are aligned causally onto the traded clock
- Relative range = (high − low) / mid
- Series = mean over WIN=24 of 1 when peer relative range exceeds traded relative range, else 0
- Peers: EURUSD←GBPUSD, GBPUSD←EURUSD, XAUUSD←XAGUSD, XAGUSD←XAUUSD
- Modes: `QcsrdFail` / `QcsrdClear` / `QcsrdBoth`
- Opened after #1043 QCSFG PASS_BELOW_0P61 1/24
- #1033 stays unsealed
- Nearest sealed series it is not: RNGAC #758. That series is the traded book's lag-1 relative-range autocorrelation. This series is the share of bars where the peer range is wider than the traded range.
- Also ≠ QCSFG #1043 signed-flow gap; ≠ QPVCR #1039 peer-volume median split of traded return; ≠ QCSP #1036 peer volume share; ≠ QCSL #1028 peer lead; ≠ Q2FZ range-step ratio
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #1043 QCSFG sealed PASS_BELOW_0P61 1/24 @ `d98b80e7`
- Passer XAUUSD H1 QcsfgBoth ≈0.0408%/day, not admitted
- Best nonpass ≈0.0330%/day, not admitted
