# quote-range-position-entropy-proxy-shock-htf (Q2EP)

Track-2 non-indicator tip: Shannon entropy of open-in-range position bins.

- `loc_o=(open−low)/(high−low)`; upper (>2/3) / mid / lower (<1/3)
- `H=−Σ p_b log(p_b) / log(3)` over WIN=24
- Modes: `QrpeFail` / `QrpeClear` / `QrpeBoth`
- ≠ QSHE #885 close-loc side-hit H; ≠ QUTE #882 Δmid-type H; ≠ QME #879 U/D/W/N H
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #885 QSHE (sealing)
- Next: `quote-wick-asymmetry-entropy-proxy-shock-htf`
