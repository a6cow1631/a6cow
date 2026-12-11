# quote-update-type-entropy-proxy-shock-htf (Q2EN)

Track-2 non-indicator tip: Shannon entropy of 5-bin signed mid-revision types.

- Δmid vs median|Δmid|: large↑ / small↑ / flat / small↓ / large↓
- `H=−Σ p_b log(p_b) / log(5)` over WIN=24
- Modes: `QuteFail` / `QuteClear` / `QuteBoth`
- ≠ QME #879 4-way U/D/W/N event H; ≠ QGFA #876 gap-fill; ≠ VENT #797 volume H
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #879 QME (sealing)
- Next: `quote-side-hit-entropy-proxy-shock-htf`
