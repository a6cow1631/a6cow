# quote-pull-intensity-proxy-shock-htf (Q2DY)

Track-2 non-indicator tip: volume-drop × |Δmid| quote-pull intensity.

- `mid=(H+L)/2`; `pull=max(0,Δ↓V)/V_lag × |Δmid|/max(|mid|,ε)`; `P=mean(pull, WIN=24)`
- Modes: `QpiFail` / `QpiClear` / `QpiBoth`
- ≠ VDT #838 range-expansion × volume-drop; ≠ HLR #835 V/rng absorb reveal
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #838 VDT (pending local seal)
- Next: `cancel-burst-asymmetry-proxy-shock-htf`
