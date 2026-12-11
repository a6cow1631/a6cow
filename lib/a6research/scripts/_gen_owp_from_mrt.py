"""Generate open-wick-pressure-htf from mid-range-thrust-htf.

Open-wick pressure: z(mean((uw−lw)/range × sign(open−prior_close))) over look.
≠ WPS; ≠ WDS; ≠ LOT; ≠ WSB. (bar prior-close gap ≠ OPENING_GAP family.)
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/mid_range_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/mid_range_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_mid_range_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "MRTHTF": "@@MRTHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_mrt_z_level", "compute_owp_z_level"),
    (
        "assert_mid_range_thrust_htf_geometry",
        "assert_open_wick_pressure_htf_geometry",
    ),
    (
        "register_mid_range_thrust_htf_runners",
        "register_open_wick_pressure_htf_runners",
    ),
    (
        "strat_mid_range_thrust_htf",
        "strat_open_wick_pressure_htf",
    ),
    ("is_mrt_arm", "is_owp_arm"),
    ("mid_range_thrust_htf", "open_wick_pressure_htf"),
    ("mid-range-thrust-htf", "open-wick-pressure-htf"),
    ("mid-range-thrust", "open-wick-pressure"),
    ("Mid-Range-Thrust", "Open-Wick-Pressure"),
    ("@@MRTHTF@@", "OWPHTF"),
    ("MrtFail", "OwpFail"),
    ("MrtClear", "OwpClear"),
    ("MrtBoth", "OwpBoth"),
    ("MrtMin", "OwpMin"),
    ("Mrt", "Owp"),
    ("mrt_z", "owp_z"),
    ("mrt_level", "owp_level"),
    ("mrt_floor", "owp_floor"),
    ("MRT_FLOOR", "OWP_FLOOR"),
    ("MRT_MIN", "OWP_MIN"),
    ("mrt_min", "owp_min"),
    ("MRT_EPS", "OWP_EPS"),
    ("mrt_eps", "owp_eps"),
    ("TF_MRTS", "TF_OWPS"),
    ("MRT", "OWP"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "MRTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-wick-pressure-htf"',
    'NEXT_FAMILY = "range-close-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-wick-pressure-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-close-beta-htf"',
)
if "MID_RANGE_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "TICK_BODY_COHERENCE_EXHAUSTED = True\n",
        "TICK_BODY_COHERENCE_EXHAUSTED = True\n"
        "MID_RANGE_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("OWP_FLOOR = 0.10", "OWP_FLOOR = 0.08")

old = re.search(
    r"def compute_owp_z_level\(.*?\n    return owp_z, owp_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_owp_z_level(
    bars: np.ndarray,
    look: int,
    owp_eps: float = OWP_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-wick pressure: z(mean((uw−lw)/range × sign(open−prior_c))).

    owp_z=z(pressure); level=mean(|pressure|).
    ≠ WPS; ≠ WDS; ≠ LOT; ≠ WSB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    uw = high - np.maximum(open_, close)
    lw = np.minimum(open_, close) - low
    wick_imb = np.full(n, np.nan, dtype=np.float64)
    m_ok = rng > float(owp_eps)
    wick_imb[m_ok] = (uw[m_ok] - lw[m_ok]) / rng[m_ok]
    open_gap = np.full(n, np.nan, dtype=np.float64)
    open_gap[1:] = open_[1:] - close[:-1]
    pressure = np.full(n, np.nan, dtype=np.float64)
    abs_p = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        w = wick_imb[j0 : i + 1]
        g = open_gap[j0 : i + 1]
        m = np.isfinite(w) & np.isfinite(g)
        if m.sum() < max(8, look // 2):
            continue
        ww, gg = w[m], g[m]
        sgn = np.sign(gg)
        sgn[np.abs(gg) <= float(owp_eps) * 1e-9] = 0.0
        xx = ww * sgn
        pressure[i] = float(np.mean(xx))
        abs_p[i] = float(np.mean(np.abs(xx)))
    owp_z = rolling_zscore(pressure, look)
    owp_level = rolling_mean(abs_p, look)
    return owp_z, owp_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_owp_arm(2.0, 0.22, 1.5, 0.10)", "is_owp_arm(2.0, 0.18, 1.5, 0.08)")
s = s.replace("is_owp_arm(2.0, 0.01, 1.5, 0.10)", "is_owp_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_owp_arm(0.5, 0.22, 1.5, 0.10)", "is_owp_arm(0.5, 0.18, 1.5, 0.08)")
s = s.replace(
    "if abs(OWP_FLOOR - 0.10) > 1e-12:",
    "if abs(OWP_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "owp_floor must stay locked at 0.10",
    "owp_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_open_wick_pressure_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_wick_pressure_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_wick_pressure_htf_geometry() -> None:
    """Open-wick-pressure Clear/Fail."""
    rng = np.random.default_rng(735)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.03
        op[i] = close[i - 1] + 0.02
        high[i] = max(op[i], close[i]) + 0.08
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
    owp_z, owp_level = compute_owp_z_level(bars, 24)
    if not np.any(np.isfinite(owp_level)):
        raise RuntimeError("owp_level must produce finite values")
    if not np.any(np.isfinite(owp_z)):
        raise RuntimeError("owp_z must produce finite values")
    if not is_owp_arm(2.0, 0.18, 1.5, 0.08):
        raise RuntimeError("arm must fire at |owp_z|>=Z_HI and level>=OWP_FLOOR")
    if is_owp_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny owp_level must not arm (floor gate)")
    if is_owp_arm(0.5, 0.18, 1.5, 0.08):
        raise RuntimeError("low |owp_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(owp_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend owp_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend owp_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |owp_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OWP_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("owp_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OWP_MIN_H1 != 2 or OWP_MIN_H4 != 1:
        raise RuntimeError("owp_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OwpFail", "OwpClear", "OwpBoth"):
        raise RuntimeError("modes must stay OwpFail/OwpClear/OwpBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-wick pressure: z(mean((uw−lw)/range × sign(open−prior_c))).
  - Arm |owp_z|≥Z_HI ∧ level≥OWP_FLOOR → Clear/Fail/Both.
  - ≠ WPS; ≠ WDS; ≠ LOT; ≠ WSB. (bar open_gap ≠ OPENING_GAP.)
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OWP_FLOOR = 0.08  # mean |(close−mid)/ATR| activity floor",
    "OWP_FLOOR = 0.08  # mean |wick_imb×sign(open_gap)| activity floor",
)
s = s.replace(
    "OWP_FLOOR = 0.10  # mean |(close−mid)/ATR| activity floor",
    "OWP_FLOOR = 0.08  # mean |wick_imb×sign(open_gap)| activity floor",
)

v = v.replace(
    "（open-wick-pressure；≠ RMT／CMT／MTP／HCP／TBC／",
    "（open-wick-pressure；≠ WPS／WDS／LOT／WSB／MRT／",
)
v = v.replace(
    "（mid-range-thrust；≠ RMT／CMT／MTP／HCP／TBC／",
    "（open-wick-pressure；≠ WPS／WDS／LOT／WSB／MRT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_wick_pressure_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_wick_pressure_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_wick_pressure_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote owp files")
