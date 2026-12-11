# mid-reversion-half-life-proxy-shock-htf (Q2EB)

Track-2 non-indicator tip: rolling AR(1) half-life of mid deviations (HL *regime*, not MEANREV_STAT fade).

- `mid=(H+L)/2`; `dev=mid−mean(mid,WIN)`; `ρ=AR1(dev)`; `H=−ln2/ln(ρ)` (clip)
- Modes: `MrhFail` / `MrhClear` / `MrhBoth`
- ≠ QFR #845 sign-flip flicker; ≠ CBA #843 Δ↓V wick cancel-burst; ≠ MEANREV_STAT z(mid−SMA)
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #845 QFR (pending local seal)
- Next: `quote-resilience-asymmetry-proxy-shock-htf`
