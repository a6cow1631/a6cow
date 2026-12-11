# quote-revision-asymmetry-proxy-shock-htf (Q2DR)

Track-2 non-indicator tip: up vs down midquote-revision magnitude asymmetry.

- `mid=(H+L)/2`; `dm=Δmid`; `λu=mean(|dm||dm>0)`; `λd=mean(|dm||dm<0)`; `A=log((λu+ε)/(λd+ε))`
- Modes: `QraFail` / `QraClear` / `QraBoth`
- ≠ ESC #817; ≠ ETK #691; ≠ Roll/CSP; ≠ QRI intensity; ≠ IAS |r|/TV asymmetry
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream seal: #817 ESC PRESCREEN_FAIL 0/6 (`6ec37534`)
- Next: `cancel-replace-ratio-proxy-shock-htf`
