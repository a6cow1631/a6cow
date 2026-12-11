# quote-refresh-intensity-proxy-shock-htf (Q2EI)

Track-2 non-indicator tip: mid-quote refresh / update rate.

- `mid=(H+L)/2`; `u=1{|Δmid|>ε}`; `R=mean(u), WIN=24`
- Modes: `QfiFail` / `QfiClear` / `QfiBoth`
- ≠ QLS #865 lifetime skew; ≠ QUC #862 adjacent-update clustering; ≠ QPI #841 pull intensity
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #865 QLS (sealed PRESCREEN_FAIL)
- Next: `quote-age-dispersion-proxy-shock-htf`
