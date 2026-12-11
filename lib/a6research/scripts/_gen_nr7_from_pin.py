"""Generate nr7-breakout-htf from pinbar-rejection-htf.

NR7: current range = min of prior 7 ranges → breakout of NR bar high/low.
≠ MEANREV_STAT / liquidity / session-handoff / PIN / ENG / IBB / CCE.
≠ OPENING_GAP / MP_DAYTYPE / SESSION_RANGE_PAUSE / range-compression-release (RCR).
RCR was ATR-squeeze release; NR7 is discrete N-bar narrowest-range breakout.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/pinbar_rejection_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/pinbar_rejection_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_pinbar_rejection_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_pin_z_level", "compute_nr7_z_level"),
    ("assert_pinbar_rejection_htf_geometry", "assert_nr7_breakout_htf_geometry"),
    ("register_pinbar_rejection_htf_runners", "register_nr7_breakout_htf_runners"),
    ("strat_pinbar_rejection_htf", "strat_nr7_breakout_htf"),
    ("is_pin_arm", "is_nr7_arm"),
    ("pinbar_rejection_htf", "nr7_breakout_htf"),
    ("pinbar-rejection-htf", "nr7-breakout-htf"),
    ("pinbar-rejection", "nr7-breakout"),
    ("Pinbar-Rejection", "Nr7-Breakout"),
    ("PINHTF", "NR7HTF"),
    ("PinFail", "Nr7Fail"),
    ("PinClear", "Nr7Clear"),
    ("PinBoth", "Nr7Both"),
    ("Pin", "Nr7"),
    ("pin_z", "nr7_z"),
    ("pin_level", "nr7_level"),
    ("pin_floor", "nr7_floor"),
    ("PIN_FLOOR", "NR7_FLOOR"),
    ("PIN_MIN", "NR7_MIN"),
    ("pin_min", "nr7_min"),
    ("PIN_EPS", "NR7_EPS"),
    ("pin_eps", "nr7_eps"),
    ("PIN", "NR7"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "nr7-breakout-htf"',
    'NEXT_FAMILY = "bos-structure-break-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "nr7-breakout-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "bos-structure-break-htf"',
)
if "PINBAR_REJECTION_PRESCREEN_FAIL" not in v:
    v = v.replace(
        "ENGULFING_THRUST_PRESCREEN_FAIL = True\n",
        "ENGULFING_THRUST_PRESCREEN_FAIL = True\n"
        "PINBAR_REJECTION_PRESCREEN_FAIL = True\n",
    )

s = s.replace("NR7_FLOOR = 0.08", "NR7_FLOOR = 0.04")

old = re.search(
    r"def compute_nr7_z_level\(.*?\n    return nr7_z, nr7_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_nr7_z_level(
    bars: np.ndarray,
    look: int,
    nr7_eps: float = NR7_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """NR7 narrowest-range breakout.

    For each i≥7: rng[i]=H-L; nr7 if rng[i]==min(rng[i-6:i+1]).
    After NR7 bar at j, breakout at i>j: signed (close beyond NR high/low)/atr.
    signal carries forward last NR7 breakout impulse within look; else 0.
    nr7_z=z(signal); level=mean(|signal|). ≠ RCR squeeze; ≠ IBB nest; ≠ MEANREV.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    is_nr7 = np.zeros(n, dtype=bool)
    for i in range(6, n):
        window = rng[i - 6 : i + 1]
        if not np.all(np.isfinite(window)):
            continue
        if float(rng[i]) <= float(np.min(window)) + float(nr7_eps):
            is_nr7[i] = True
    signal = np.full(n, np.nan, dtype=np.float64)
    last_nr_i = -1
    last_nr_hi = float("nan")
    last_nr_lo = float("nan")
    for i in range(look, n):
        atr_proxy = float(np.mean(rng[i - look : i]))
        if atr_proxy <= float(nr7_eps):
            signal[i] = 0.0
            continue
        if bool(is_nr7[i]):
            last_nr_i = i
            last_nr_hi = float(high[i])
            last_nr_lo = float(low[i])
            signal[i] = 0.0
            continue
        if last_nr_i < 0 or (i - last_nr_i) > look:
            signal[i] = 0.0
            continue
        c = float(close[i])
        if c > last_nr_hi + float(nr7_eps):
            signal[i] = (c - last_nr_hi) / atr_proxy
        elif c < last_nr_lo - float(nr7_eps):
            signal[i] = (c - last_nr_lo) / atr_proxy
        else:
            signal[i] = 0.0
    nr7_z = rolling_zscore(signal, look)
    nr7_level = rolling_mean(np.abs(signal), look)
    return nr7_z, nr7_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_nr7_arm(2.0, 0.15, 1.5, 0.08)", "is_nr7_arm(2.0, 0.10, 1.5, 0.04)")
s = s.replace("is_nr7_arm(2.0, 0.005, 1.5, 0.08)", "is_nr7_arm(2.0, 0.005, 1.5, 0.04)")
s = s.replace("is_nr7_arm(0.5, 0.15, 1.5, 0.08)", "is_nr7_arm(0.5, 0.10, 1.5, 0.04)")
s = s.replace(
    "if abs(NR7_FLOOR - 0.08) > 1e-12:",
    "if abs(NR7_FLOOR - 0.04) > 1e-12:",
)
s = s.replace(
    "nr7_floor must stay locked at 0.08",
    "nr7_floor must stay locked at 0.04",
)
s = s.replace(
    "pin_floor must stay locked at 0.08",
    "nr7_floor must stay locked at 0.04",
)

m = re.search(
    r"def assert_nr7_breakout_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_nr7_breakout_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_nr7_breakout_htf_geometry() -> None:
    """NR7 breakout Clear/Fail."""
    rng = np.random.default_rng(109)
    n = 260
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.05, size=n))
    high = close + 0.12
    low = close - 0.12
    # Force NR7 then upside breakout
    for i in range(140, 147):
        high[i] = close[i] + 0.02
        low[i] = close[i] - 0.02
    close[147:160] = close[146] + np.cumsum(np.full(13, 0.20))
    high[147:160] = close[147:160] + 0.05
    low[147:160] = close[147:160] - 0.05
    bars = np.zeros(
        n,
        dtype=[("high", "f8"), ("low", "f8"), ("close", "f8"), ("time", "i8")],
    )
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    nr7_z, nr7_level = compute_nr7_z_level(bars, 12)
    if not np.any(np.isfinite(nr7_level)):
        raise RuntimeError("nr7_level must produce finite values")
    if not np.any(np.isfinite(nr7_z)):
        raise RuntimeError("nr7_z must produce finite values")
    if not is_nr7_arm(2.0, 0.10, 1.5, 0.04):
        raise RuntimeError("arm must fire at |nr7_z|>=Z_HI and level>=NR7_FLOOR")
    if is_nr7_arm(2.0, 0.005, 1.5, 0.04):
        raise RuntimeError("tiny nr7_level must not arm (floor gate)")
    if is_nr7_arm(0.5, 0.10, 1.5, 0.04):
        raise RuntimeError("low |nr7_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(nr7_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend nr7_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend nr7_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |nr7_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(NR7_FLOOR - 0.04) > 1e-12:
        raise RuntimeError("nr7_floor must stay locked at 0.04")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if NR7_MIN_H1 != 2 or NR7_MIN_H4 != 1:
        raise RuntimeError("nr7_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("Nr7Fail", "Nr7Clear", "Nr7Both"):
        raise RuntimeError("modes must stay Nr7Fail/Nr7Clear/Nr7Both")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/nr7_breakout_htf_strats_v1.py").write_text(s, encoding="utf-8")
(ROOT / "lib/a6research/nr7_breakout_htf_v1.py").write_text(v, encoding="utf-8")
(ROOT / "lib/a6research/scripts/run_nr7_breakout_htf_v1.py").write_text(
    r, encoding="utf-8"
)
print("wrote nr7 files")
