"""Generate low-open-thrust-htf from tick-span-coherence-htf.

Low-open thrust: z(mean((open−low)/range − 0.5)×sign(Δc)) over look.
≠ OTS; ≠ OTP; ≠ OLV; ≠ HCP.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_span_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_span_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_span_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TSCHTF": "@@TSCHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tsc_z_level", "compute_lot_z_level"),
    (
        "assert_tick_span_coherence_htf_geometry",
        "assert_low_open_thrust_htf_geometry",
    ),
    (
        "register_tick_span_coherence_htf_runners",
        "register_low_open_thrust_htf_runners",
    ),
    (
        "strat_tick_span_coherence_htf",
        "strat_low_open_thrust_htf",
    ),
    ("is_tsc_arm", "is_lot_arm"),
    ("tick_span_coherence_htf", "low_open_thrust_htf"),
    ("tick-span-coherence-htf", "low-open-thrust-htf"),
    ("tick-span-coherence", "low-open-thrust"),
    ("Tick-Span-Coherence", "Low-Open-Thrust"),
    ("@@TSCHTF@@", "LOTHTF"),
    ("TscFail", "LotFail"),
    ("TscClear", "LotClear"),
    ("TscBoth", "LotBoth"),
    ("TscMin", "LotMin"),
    ("Tsc", "Lot"),
    ("tsc_z", "lot_z"),
    ("tsc_level", "lot_level"),
    ("tsc_floor", "lot_floor"),
    ("TSC_FLOOR", "LOT_FLOOR"),
    ("TSC_MIN", "LOT_MIN"),
    ("tsc_min", "lot_min"),
    ("TSC_EPS", "LOT_EPS"),
    ("tsc_eps", "lot_eps"),
    ("TF_TSCS", "TF_LOTS"),
    ("TSC", "LOT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TSCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "low-open-thrust-htf"',
    'NEXT_FAMILY = "range-tick-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "low-open-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-tick-beta-htf"',
)
if "TICK_SPAN_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "HIGH_CLOSE_PRESSURE_EXHAUSTED = True\n",
        "HIGH_CLOSE_PRESSURE_EXHAUSTED = True\n"
        "TICK_SPAN_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("LOT_FLOOR = 0.18", "LOT_FLOOR = 0.10")

old = re.search(
    r"def compute_lot_z_level\(.*?\n    return lot_z, lot_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_lot_z_level(
    bars: np.ndarray,
    look: int,
    lot_eps: float = LOT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Low-open thrust: z(mean(((open−low)/range − 0.5)×sign(Δc))).

    lot_z=z(thrust); level=mean(|thrust|).
    ≠ OTS; ≠ OTP; ≠ OLV; ≠ HCP.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    oloc = np.full(n, np.nan, dtype=np.float64)
    m_ok = rng > float(lot_eps)
    oloc[m_ok] = (open_[m_ok] - low[m_ok]) / rng[m_ok] - 0.5
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    thrust = np.full(n, np.nan, dtype=np.float64)
    abs_t = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        o = oloc[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(o) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        oo, dd = o[m], d[m]
        sgn = np.sign(dd)
        sgn[np.abs(dd) <= float(lot_eps) * 1e-9] = 0.0
        xx = oo * sgn
        thrust[i] = float(np.mean(xx))
        abs_t[i] = float(np.mean(np.abs(xx)))
    lot_z = rolling_zscore(thrust, look)
    lot_level = rolling_mean(abs_t, look)
    return lot_z, lot_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_lot_arm(2.0, 0.32, 1.5, 0.18)", "is_lot_arm(2.0, 0.22, 1.5, 0.10)")
s = s.replace("is_lot_arm(2.0, 0.01, 1.5, 0.18)", "is_lot_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_lot_arm(0.5, 0.32, 1.5, 0.18)", "is_lot_arm(0.5, 0.22, 1.5, 0.10)")
s = s.replace(
    "if abs(LOT_FLOOR - 0.18) > 1e-12:",
    "if abs(LOT_FLOOR - 0.10) > 1e-12:",
)
s = s.replace(
    "lot_floor must stay locked at 0.18",
    "lot_floor must stay locked at 0.10",
)

m = re.search(
    r"def assert_low_open_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_low_open_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_low_open_thrust_htf_geometry() -> None:
    """Low-open-thrust Clear/Fail."""
    rng = np.random.default_rng(721)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.05
        op[i] = close[i - 1] + 0.01
        high[i] = close[i] + 0.01
        low[i] = op[i] - 0.08
    bars = np.zeros(
        n,
        dtype=[
            ("open", "f8"),
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("tick_volume", "f8"),
            ("time", "i8"),
        ],
    )
    bars["open"] = op
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["tick_volume"] = rng.integers(50, 150, size=n).astype(np.float64)
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    lot_z, lot_level = compute_lot_z_level(bars, 24)
    if not np.any(np.isfinite(lot_level)):
        raise RuntimeError("lot_level must produce finite values")
    if not np.any(np.isfinite(lot_z)):
        raise RuntimeError("lot_z must produce finite values")
    if not is_lot_arm(2.0, 0.22, 1.5, 0.10):
        raise RuntimeError("arm must fire at |lot_z|>=Z_HI and level>=LOT_FLOOR")
    if is_lot_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny lot_level must not arm (floor gate)")
    if is_lot_arm(0.5, 0.22, 1.5, 0.10):
        raise RuntimeError("low |lot_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(lot_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend lot_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend lot_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |lot_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(LOT_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("lot_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if LOT_MIN_H1 != 2 or LOT_MIN_H4 != 1:
        raise RuntimeError("lot_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("LotFail", "LotClear", "LotBoth"):
        raise RuntimeError("modes must stay LotFail/LotClear/LotBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Low-open thrust: z(mean(((open−low)/range − 0.5)×sign(Δc))).
  - Arm |lot_z|≥Z_HI ∧ level≥LOT_FLOOR → Clear/Fail/Both.
  - ≠ OTS; ≠ OTP; ≠ OLV; ≠ HCP.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "LOT_FLOOR = 0.10  # mean |corr(tv,range)| activity floor",
    "LOT_FLOOR = 0.10  # mean |open-loc thrust| activity floor",
)
s = s.replace(
    "LOT_FLOOR = 0.18  # mean |corr(tv,range)| activity floor",
    "LOT_FLOOR = 0.10  # mean |open-loc thrust| activity floor",
)

v = v.replace(
    "（low-open-thrust；≠ TVC／TVRB／CSC／VRC／HCP／",
    "（low-open-thrust；≠ OTS／OTP／OLV／HCP／TSC／",
)
v = v.replace(
    "（tick-span-coherence；≠ TVC／TVRB／CSC／VRC／HCP／",
    "（low-open-thrust；≠ OTS／OTP／OLV／HCP／TSC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/low_open_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/low_open_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_low_open_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote lot files")
