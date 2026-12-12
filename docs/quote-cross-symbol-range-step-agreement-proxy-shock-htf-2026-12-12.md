# quote-cross-symbol-range-step-agreement-proxy-shock-htf (Q2GK)

Track-2 non-indicator tip: share of bars where the peer range step agrees with the traded range step.

- Peer high and low are aligned causally onto the traded clock
- Relative range = (high − low) / mid
- Range step = sign of the change in relative range versus the prior bar
- Series = mean over WIN=24 of 1 when the peer range step and the traded range step have the same sign, else 0
- Peers: EURUSD←GBPUSD, GBPUSD←EURUSD, XAUUSD←XAGUSD, XAGUSD←XAUUSD
- Modes: `QcsraFail` / `QcsraClear` / `QcsraBoth`
- Opened after #1047 QCSRD PRESCREEN_FAIL 0/6
- #1033 stays unsealed
- Nearest sealed series it is not: Q2FZ range-step ratio. That series is the traded book's current range divided by its prior range. This series is the share of bars where the peer range step agrees with the traded range step.
- Also ≠ RNGAC #758; ≠ QCSRD #1047 peer range dominance; ≠ QCSFG #1043 signed-flow gap; ≠ QPVCR #1039 peer-volume median split of traded return; ≠ QCSP #1036 peer volume share; ≠ QCSL #1028 peer lead
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #1047 QCSRD sealed PRESCREEN_FAIL 0/6 @ `bdfe9fac`
- Best nonpass ≈0.00219%/day, not admitted
