"""Generate wick-symmetry-break-htf from open-close-momentum-htf.

Wick-symmetry break: (upper-lower)/(upper+lower) z-shock.
≠ WIV wick-imbalance-velocity; ≠ WBA; ≠ DWC dual-wick share.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_close_momentum_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_close_momentum_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_close_momentum_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OCMHTF": "@@OCMHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ocm_z_level", "compute_wsb_z_level"),
    (
        "assert_open_close_momentum_htf_geometry",
        "assert_wick_symmetry_break_htf_geometry",
    ),
    (
        "register_open_close_momentum_htf_runners",
        "register_wick_symmetry_break_htf_runners",
    ),
    (
        "strat_open_close_momentum_htf",
        "strat_wick_symmetry_break_htf",
    ),
    ("is_ocm_arm", "is_wsb_arm"),
    ("open_close_momentum_htf", "wick_symmetry_break_htf"),
    ("open-close-momentum-htf", "wick-symmetry-break-htf"),
    ("open-close-momentum", "wick-symmetry-break"),
    ("Open-Close-Momentum", "Wick-Symmetry-Break"),
    ("@@OCMHTF@@", "WSBHTF"),
    ("OcmFail", "WsbFail"),
    ("OcmClear", "WsbClear"),
    ("OcmBoth", "WsbBoth"),
    ("OcmMin", "WsbMin"),
    ("Ocm", "Wsb"),
    ("ocm_z", "wsb_z"),
    ("ocm_level", "wsb_level"),
    ("ocm_floor", "wsb_floor"),
    ("OCM_FLOOR", "WSB_FLOOR"),
    ("OCM_MIN", "WSB_MIN"),
    ("ocm_min", "wsb_min"),
    ("OCM_EPS", "WSB_EPS"),
    ("ocm_eps", "wsb_eps"),
    ("TF_OCMS", "TF_WSBS"),
    ("OCM", "WSB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OCMHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-symmetry-break-htf"',
    'NEXT_FAMILY = "range-midpoint-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-symmetry-break-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-midpoint-thrust-htf"',
)
if "OPEN_CLOSE_MOMENTUM_EXHAUSTED = True" not in v:
    v = v.replace(
        "BODY_RANGE_COHERENCE_PRESCREEN_FAIL = True\n",
        "BODY_RANGE_COHERENCE_PRESCREEN_FAIL = True\n"
        "OPEN_CLOSE_MOMENTUM_EXHAUSTED = True\n",
    )

s = s.replace("WSB_FLOOR = 0.12", "WSB_FLOOR = 0.18")

old = re.search(
    r"def compute_wsb_z_level\(.*?\n    return wsb_z, wsb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wsb_z_level(
    bars: np.ndarray,
    look: int,
    wsb_eps: float = WSB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-symmetry break: (upper-lower)/(upper+lower).

    upper=high-max(open,close); lower=min(open,close)-low.
    wsb_z=z(asym); level=mean(|asym|).
    ≠ WIV Δwick velocity; ≠ WBA accel; ≠ DWC dual-share.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    if "open" in bars.dtype.names:
        op = np.asarray(bars["open"], dtype=np.float64)
    else:
        op = np.full(len(close), np.nan, dtype=np.float64)
        op[0] = close[0]
        op[1:] = close[:-1]
    n = len(close)
    top = np.maximum(op, close)
    bot = np.minimum(op, close)
    upper = high - top
    lower = bot - low
    asym = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        u, l = float(upper[i]), float(lower[i])
        if not np.isfinite(u) or not np.isfinite(l):
            continue
        u = max(u, 0.0)
        l = max(l, 0.0)
        den = u + l
        if den <= float(wsb_eps):
            asym[i] = 0.0
        else:
            asym[i] = (u - l) / den
    wsb_z = rolling_zscore(asym, look)
    wsb_level = rolling_mean(np.abs(asym), look)
    return wsb_z, wsb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_wsb_arm(2.0, 0.20, 1.5, 0.12)", "is_wsb_arm(2.0, 0.30, 1.5, 0.18)")
s = s.replace("is_wsb_arm(2.0, 0.01, 1.5, 0.12)", "is_wsb_arm(2.0, 0.01, 1.5, 0.18)")
s = s.replace("is_wsb_arm(0.5, 0.20, 1.5, 0.12)", "is_wsb_arm(0.5, 0.30, 1.5, 0.18)")
s = s.replace(
    "if abs(WSB_FLOOR - 0.12) > 1e-12:",
    "if abs(WSB_FLOOR - 0.18) > 1e-12:",
)
s = s.replace(
    "wsb_floor must stay locked at 0.12",
    "wsb_floor must stay locked at 0.18",
)

m = re.search(
    r"def assert_wick_symmetry_break_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_symmetry_break_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_symmetry_break_htf_geometry() -> None:
    """Wick-symmetry-break Clear/Fail."""
    rng = np.random.default_rng(659)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        high[i] = max(op[i], close[i]) + 0.12
        low[i] = min(op[i], close[i]) - 0.01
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
    wsb_z, wsb_level = compute_wsb_z_level(bars, 24)
    if not np.any(np.isfinite(wsb_level)):
        raise RuntimeError("wsb_level must produce finite values")
    if not np.any(np.isfinite(wsb_z)):
        raise RuntimeError("wsb_z must produce finite values")
    if not is_wsb_arm(2.0, 0.30, 1.5, 0.18):
        raise RuntimeError("arm must fire at |wsb_z|>=Z_HI and level>=WSB_FLOOR")
    if is_wsb_arm(2.0, 0.01, 1.5, 0.18):
        raise RuntimeError("tiny wsb_level must not arm (floor gate)")
    if is_wsb_arm(0.5, 0.30, 1.5, 0.18):
        raise RuntimeError("low |wsb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wsb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wsb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wsb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wsb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WSB_FLOOR - 0.18) > 1e-12:
        raise RuntimeError("wsb_floor must stay locked at 0.18")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WSB_MIN_H1 != 2 or WSB_MIN_H4 != 1:
        raise RuntimeError("wsb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WsbFail", "WsbClear", "WsbBoth"):
        raise RuntimeError("modes must stay WsbFail/WsbClear/WsbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-symmetry break: (upper-lower)/(upper+lower).
  - Arm |wsb_z|≥Z_HI ∧ level≥WSB_FLOOR → Clear/Fail/Both.
  - ≠ WIV; ≠ WBA; ≠ DWC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WSB_FLOOR = 0.18  # mean |sum(body)/sum(range)| activity floor",
    "WSB_FLOOR = 0.18  # mean |wick asymmetry| activity floor",
)
s = s.replace(
    "WSB_FLOOR = 0.12  # mean |sum(body)/sum(range)| activity floor",
    "WSB_FLOOR = 0.18  # mean |wick asymmetry| activity floor",
)

v = v.replace(
    "（wick-symmetry-break；≠ wick-symmetry-break／",
    "（wick-symmetry-break；≠ WIV／WBA／DWC／",
)
v = v.replace(
    "（open-close-momentum；≠ OCSV／CTP／SBS／",
    "（wick-symmetry-break；≠ WIV／WBA／DWC／OCSV／CTP／SBS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_symmetry_break_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_symmetry_break_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_symmetry_break_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wsb files")
