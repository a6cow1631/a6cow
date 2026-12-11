# quote-lifetime-skew-proxy-shock-htf (Q2EH)

Track-2 non-indicator tip: up vs down quote-lifetime log-skew.

- `mid=(H+L)/2`; update when `|Δmid|>ε`; `L` = bars since previous update
- `S=log((mean Lu)/(mean Ld), WIN=24)` where Lu/Ld keyed by start-update sign
- Modes: `QlsFail` / `QlsClear` / `QlsBoth`
- ≠ QUC #862 adjacent-update clustering; ≠ QTA #860 touch-half levels; ≠ QPD #830 queue-position decay
- ≠ QLT mean quiet-run lifetime
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #862 QUC (sealed PRESCREEN_FAIL)
- Next: `quote-refresh-intensity-proxy-shock-htf`
