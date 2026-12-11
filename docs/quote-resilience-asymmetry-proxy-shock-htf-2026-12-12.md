# quote-resilience-asymmetry-proxy-shock-htf (Q2EC)

Track-2 non-indicator tip: up vs down mid-jump resilience asymmetry.

- `mid=(H+L)/2`; after up: `ru=max(0,−dm)/dm_lag`; after down: `rd=max(0,dm)/(−dm_lag)`
- `A=log((mean(ru)+ε)/(mean(rd)+ε), WIN=24)`
- Modes: `QrsFail` / `QrsClear` / `QrsBoth`
- ≠ MRH #848 symmetric AR(1) HL; ≠ QFR #845 sign-flip flicker; ≠ DRS #826 range-compression speed
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #848 MRH (pending local seal)
- Next: `spread-recovery-skew-proxy-shock-htf`
