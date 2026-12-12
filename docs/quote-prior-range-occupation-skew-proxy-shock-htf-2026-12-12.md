# quote-prior-range-occupation-skew-proxy-shock-htf (Q2FL)

Track-2 non-indicator tip: which half of the prior-range envelope the current bar occupies.

- Envelope = max high / min low of the prior WIN=24 bars
- `up_occ` / `dn_occ` = current-bar overlap with the envelope upper / lower half
- `skew = (up_occ − dn_occ) / (up_occ + dn_occ)`; no overlap maps to `0`
- Series = rolling mean of skew over WIN=24, clipped path stays in `[-1, 1]`, then demean
- Modes: `QprosFail` / `QprosClear` / `QprosBoth`
- Skipped failed-extension, extension-rate, and extension-count: renames of prior-range boundary extension QRBE #954
- Skipped `quote-close-excursion-balance`: another statistic of the same close-path series
- ≠ QRBE #954; ≠ OVD #646 overlap size; ≠ QRPE #888; ≠ QSHE #885; ≠ WKI #642; ≠ Donchian width #491; ≠ close-path QCSC #951 / QCPT #948
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #954 QRBE (sealed PRESCREEN_FAIL 0/6, best proxy ~0.0409%/d not admitted)
- Next class is chosen at seal. Do not chain a boundary-extension rename or another close-path statistic.
