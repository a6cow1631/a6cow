# depth-replenish-speed-proxy-shock-htf (Q2DT)

Track-2 non-indicator tip: OHLC range-compression replenish speed.

- `rng=H−L`; `speed=max(0,rng[i−1]−rng[i])/max(rng[i−1],ε)`; `S=mean(speed, WIN=24)`
- Modes: `DrsFail` / `DrsClear` / `DrsBoth`
- ≠ CRR #823; ≠ QRA #820; ≠ DRP TV rebound-after-drain magnitude
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream seal: #823 CRR ZERO_FAMILY_EXHAUSTED 0/24 (`5fcf33b6`)
- Next: `queue-position-decay-proxy-shock-htf`
