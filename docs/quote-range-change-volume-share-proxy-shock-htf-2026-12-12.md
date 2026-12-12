# quote-range-change-volume-share-proxy-shock-htf (Q2FM)

Track-2 non-indicator tip: whether volume sits on bars whose range expanded or contracted.

- `range = high − low`
- Expand if range rose versus the prior bar; contract if range fell
- `share = (V_expand − V_contract) / (V_expand + V_contract)` over WIN=24, clipped to `[-1, 1]`, then demean
- Unchanged range contributes neither side; no expand/contract volume maps to `0`
- Modes: `QrcvsFail` / `QrcvsClear` / `QrcvsBoth`
- Skipped prior-range occupation, boundary-extension, and overlap renames
- Skipped `quote-close-excursion-balance`: another statistic of the same close-path series
- ≠ QPROS #958; ≠ QRBE #954; ≠ OVD #646; ≠ RVOLC #771 range-level vs volume crosscorr; ≠ VCONC #794; ≠ QCSC #951; ≠ QCPT #948; ≠ WKI #642
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #958 QPROS (sealed ZERO 0/24, best proxy ~0.0391%/d not admitted)
- Next class is chosen at seal. Do not chain an occupation, boundary, or overlap rename, or another close-path statistic.
