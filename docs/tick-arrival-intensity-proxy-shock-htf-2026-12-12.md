# tick-arrival-intensity-proxy-shock-htf (Q2DM)

Track-2 non-indicator tip: time-normalized tick arrival intensity.

- `Δt = max(time[i]−time[i−1], 1)`; raw `λ = V/Δt`; smooth `mean(λ, WIN=24)`
- Modes: `TickaiFail` / `TickaiClear` / `TickaiBoth`
- ≠ #797 VENT; ≠ #794 VCONC; ≠ RELVB/SVBURST volume-burst; ≠ TAI proxy (`TV/mean−1`); ≠ ×vol; ≠ OPENING_GAP
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream seal: #797 VENT PRESCREEN_FAIL 0/6 (`3cab473b`)
- Next: `quote-volatility-proxy-shock-htf`
