# hidden-liquidity-reveal-proxy-shock-htf (Q2DW)

Track-2 non-indicator tip: V/rng absorption-density reveal surge.

- `absorb=V/max(H−L,ε)`; `reveal=max(0,absorb[i]−absorb[i−1])/max(absorb[i−1],ε)`; `H=mean(reveal, WIN=24)`
- Modes: `HlrFail` / `HlrClear` / `HlrBoth`
- ≠ RLS #832 V-weighted rest skew; ≠ QPD #830 queue extremity decay; ≠ WKI wick asymmetry
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #832 RLS (pending local seal)
- Next: `visible-depth-thinning-proxy-shock-htf`
