# quote-microstructure-entropy-proxy-shock-htf (Q2EM)

Track-2 non-indicator tip: Shannon entropy of 4-way quote-event mix.

- Events: U mid↑ / D mid↓ / W flat+widen / N flat+hold
- `H=−Σ p_c log(p_c) / log(4)` over WIN=24
- Modes: `QmeFail` / `QmeClear` / `QmeBoth`
- ≠ QGFA #876 gap-fill asym; ≠ QSS #873 age skew; ≠ VENT #797 volume Shannon H
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #876 QGFA (sealed PRESCREEN_FAIL)
- Next: `quote-update-type-entropy-proxy-shock-htf`
