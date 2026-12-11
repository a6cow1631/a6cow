# quote-age-dispersion-proxy-shock-htf (Q2EJ)

Track-2 non-indicator tip: dispersion of current quote age.

- `mid=(H+L)/2`; `age` = bars since last `|Δmid|>ε` update (0 on update)
- `D=std(age), WIN=24`
- Modes: `QadFail` / `QadClear` / `QadBoth`
- ≠ QRI #582 revision-gated |r|; ≠ QLS #865 lifetime skew; ≠ QUC #862 update clustering
- ≠ QFI #868 mean refresh rate
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #868 QFI (pending local seal)
- Next: `quote-staleness-skew-proxy-shock-htf`
