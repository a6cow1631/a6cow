# quote-range-boundary-extension-asymmetry-proxy-shock-htf (Q2FK)

Track-2 non-indicator tip: which side of the prior range is being extended.

- `up_ext = max(high − prior high, 0)`
- `dn_ext = max(prior low − low, 0)`
- `asym = (Σ up_ext − Σ dn_ext) / (Σ up_ext + Σ dn_ext)` over WIN=24, clipped to `[-1, 1]`, then demean
- No boundary extension maps to `0`
- Modes: `QrbeFail` / `QrbeClear` / `QrbeBoth`
- Skipped `quote-close-excursion-balance`: another statistic of the same close-path series as tortuosity, concentration, efficiency, and step size
- Skipped `quote-close-sign-change-rate`: flip rate is lag-1 close-sign autocorrelation
- ≠ QCSC #951; ≠ QCPT #948; ≠ REP #641; ≠ QBCT #944; ≠ WKI #642 within-bar wick imbalance; ≠ OVD #646 overlap; ≠ QRRE #942
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #951 QCSC (sealed ZERO 0/24, best proxy ~0.0662%/d not admitted)
- Next class is chosen at seal. Do not chain another close-path statistic.
