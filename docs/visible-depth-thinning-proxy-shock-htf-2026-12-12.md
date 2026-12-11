# visible-depth-thinning-proxy-shock-htf (Q2DX)

Track-2 non-indicator tip: range-expansion × volume-drop depth thinning.

- `rng=H−L`; `thin=max(0,Δ↑rng)/rng_lag × max(0,Δ↓V)/V_lag`; `T=mean(thin, WIN=24)`
- Modes: `VdtFail` / `VdtClear` / `VdtBoth`
- ≠ HLR #835 V/rng absorb reveal; ≠ RLS #832 V-weighted rest skew
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #835 HLR (pending local seal)
- Next: `quote-pull-intensity-proxy-shock-htf`
