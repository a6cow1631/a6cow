# quote-staleness-skew-proxy-shock-htf (Q2EK)

Track-2 non-indicator tip: up vs down last-update quote-staleness log-skew.

- `mid=(H+L)/2`; `age` = bars since last update; `last_sign` = sign of last `|Δmid|>ε`
- `S=log((mean age|up)/(mean age|down), WIN=24)`
- Modes: `QssFail` / `QssClear` / `QssBoth`
- ≠ QAD #870 std(age); ≠ QRI #868 mean refresh rate; ≠ QLS #865 completed-lifetime skew
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #870 QAD (sealed PRESCREEN_FAIL)
- Next: `quote-gap-fill-asymmetry-proxy-shock-htf`
