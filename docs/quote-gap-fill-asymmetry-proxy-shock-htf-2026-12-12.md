# quote-gap-fill-asymmetry-proxy-shock-htf (Q2EL)

Track-2 non-indicator tip: up vs down **bar** open-gap fill asymmetry.

- `g=open[i]−close[i−1]` (every bar; **≠ session OPENING_GAP**)
- up: `fu=max(0,open−close)/g`; down: `fd=max(0,close−open)/(−g)`
- `A=log((mean fu)/(mean fd), WIN=24)`
- Modes: `QgfaFail` / `QgfaClear` / `QgfaBoth`
- ≠ QSS #873 age staleness skew; ≠ QAD #870 std(age); ≠ QRI #868 refresh rate
- ≠ OPENING_GAP session/calendar open
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #873 QSS (sealed PRESCREEN_FAIL)
- Next: `quote-microstructure-entropy-proxy-shock-htf`
