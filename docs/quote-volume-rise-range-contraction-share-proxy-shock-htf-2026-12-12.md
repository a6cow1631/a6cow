# quote-volume-rise-range-contraction-share-proxy-shock-htf (Q2GL)

Track-2 non-indicator tip: share of bars where tick volume rose while the bar range contracted.

- A bar is a joint event when tick volume exceeds the prior bar and high−low is smaller than the prior bar
- Series = mean over WIN=24 of 1 on a joint-event bar, else 0
- Modes: `QvrrcFail` / `QvrrcClear` / `QvrrcBoth`
- Opened after #1051 QCSRA ZERO 0/24
- Left the peer-range layer after #1047 and #1051
- #1033 stays unsealed
- Nearest sealed series it is not: QVRS #994 volume-rise share. That series is the share of bars whose tick volume rose. This series also requires the bar range to contract.
- Also ≠ QRCVS #962 range-change volume share; ≠ QCSRA #1051 peer range-step agreement; ≠ QCSRD #1047 peer range dominance; ≠ QCSFG #1043 signed-flow gap; ≠ QPVCR #1039 peer-volume median split of traded return; ≠ QCSP #1036 peer volume share; ≠ QCSL #1028 peer lead
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #1051 QCSRA sealed ZERO 0/24 @ `be73be19`
- Best nonpass ≈0.0292%/day, not admitted
