# quote-volume-recovery-bars-proxy-shock-htf (Q2FU)

Track-2 non-indicator tip: length of the current tick-volume stretch that has stayed above the window median.

- `median = median(tick_volume)` over WIN=24
- If current volume is at or below the median, recovery age = 0
- Otherwise age = consecutive bars ending now whose volume stayed above that median
- `series = age / WIN`
- Modes: `QvrbFail` / `QvrbClear` / `QvrbBoth`
- Opened after #981 QEBVS PASS_BELOW_0P61 1/24
- Skipped extreme-bar volume share, body/range, and clock-hour volume renames
- ≠ QEBVS #981; ≠ RELVB #785; ≠ UVAC #718; ≠ QVSK #972; ≠ QVHR #975; ≠ clock-hour volume
- Params: `Z_HI=1.50`, `Z_FAIL=0.40`, `EXT_Z=0.35`, `LOOK_H1/H4=24/12`, `COST_MULT=1.5`
- `_safe_sim` IndexError harden retained
- `ENABLE=false`; claimable holds ≈0.2782%/day
- Upstream tip: #981 QEBVS sealed PASS_BELOW_0P61 1/24 @ `675b8ebb` (best passer ≈0.0238%/day, not admitted)
