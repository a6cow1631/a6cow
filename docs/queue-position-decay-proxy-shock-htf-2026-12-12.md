# queue-position-decay-proxy-shock-htf (Q2DU)

Track-2 non-indicator tip: OHLC queue-position extremity decay.

- `loc=(C−L)/(H−L)`; `q=|2·loc−1|`; `decay=max(0,q[i−1]−q[i])/max(q[i−1],ε)`; `Q=mean(decay, WIN=24)`
- Modes: `QpdFail` / `QpdClear` / `QpdBoth`
- ≠ DRS #826 range-compression speed; ≠ CRR #823 wick/|Δmid|
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #826 DRS (pending local seal)
- Next: `resting-liquidity-skew-proxy-shock-htf`
