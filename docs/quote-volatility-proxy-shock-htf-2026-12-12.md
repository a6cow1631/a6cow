# quote-volatility-proxy-shock-htf (Q2DN)

Track-2 non-indicator tip: Parkinson high–low quote-range volatility.

- `pk = (ln(H/L))^2 / (4 ln 2)`; `Q = mean(pk, WIN=24)`
- Modes: `QvolFail` / `QvolClear` / `QvolBoth`
- ≠ #801 TICKAI; ≠ #797 VENT; ≠ volume-burst/HHI/entropy; ≠ HistVol; ≠ ATR-pct; ≠ ChaikinVol
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream seal: #801 TICKAI PRESCREEN_FAIL 0/6 (`fcf891c5`)
- Next: `trade-sign-persistence-proxy-shock-htf`
