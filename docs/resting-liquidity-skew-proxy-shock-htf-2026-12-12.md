# resting-liquidity-skew-proxy-shock-htf (Q2DV)

Track-2 non-indicator tip: volume-weighted resting bid/ask liquidity skew.

- `bid_rest=V·(H−C)/rng`; `ask_rest=V·(C−L)/rng`; `skew=(bid−ask)/max(bid+ask,ε)`; `R=mean(skew, WIN=24)`
- Modes: `RlsFail` / `RlsClear` / `RlsBoth`
- ≠ QPD #830 queue extremity decay; ≠ DRS #826 range-compression speed; ≠ WKI wick asymmetry
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #830 QPD (pending local seal)
- Next: `hidden-liquidity-reveal-proxy-shock-htf`
