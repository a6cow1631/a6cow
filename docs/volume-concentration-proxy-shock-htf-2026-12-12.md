# volume-concentration-proxy-shock-htf (Q2DK)

Track-2 non-indicator tip: window volume HHI concentration.

- `C = Σ (V_i / ΣV)^2` over WIN=24 (causal)
- Modes: `VconcFail` / `VconcClear` / `VconcBoth`
- ≠ #785 RELVB; ≠ #791 SVBURST; ≠ ×vol crosscorr; ≠ OPENING_GAP
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream seal: #791 SVBURST PRESCREEN_FAIL 0/6 (`25c050d8`)
- Next: `volume-entropy-proxy-shock-htf` (pivot away from volume-burst family if PRESCREEN_FAIL continues)
