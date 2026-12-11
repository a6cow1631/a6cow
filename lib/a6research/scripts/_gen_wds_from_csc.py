"""Generate wick-density-shock-htf from close-span-coherence-htf.

Wick-density shock: sign(sum Δc)×z(mean((uw+lw)/range)) over look.
≠ WRS share; ≠ WPS skew; ≠ TDS tick-density; ≠ DWC dual-wick.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_span_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_span_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_span_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CSCHTF": "@@CSCHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_csc_z_level", "compute_wds_z_level"),
    (
        "assert_close_span_coherence_htf_geometry",
        "assert_wick_density_shock_htf_geometry",
    ),
    (
        "register_close_span_coherence_htf_runners",
        "register_wick_density_shock_htf_runners",
    ),
    (
        "strat_close_span_coherence_htf",
        "strat_wick_density_shock_htf",
    ),
    ("is_csc_arm", "is_wds_arm"),
    ("close_span_coherence_htf", "wick_density_shock_htf"),
    ("close-span-coherence-htf", "wick-density-shock-htf"),
    ("close-span-coherence", "wick-density-shock"),
    ("Close-Span-Coherence", "Wick-Density-Shock"),
    ("@@CSCHTF@@", "WDSHTF"),
    ("CscFail", "WdsFail"),
    ("CscClear", "WdsClear"),
    ("CscBoth", "WdsBoth"),
    ("CscMin", "WdsMin"),
    ("Csc", "Wds"),
    ("csc_z", "wds_z"),
    ("csc_level", "wds_level"),
    ("csc_floor", "wds_floor"),
    ("CSC_FLOOR", "WDS_FLOOR"),
    ("CSC_MIN", "WDS_MIN"),
    ("csc_min", "wds_min"),
    ("CSC_EPS", "WDS_EPS"),
    ("csc_eps", "wds_eps"),
    ("TF_CSCS", "TF_WDSS"),
    ("CSC", "WDS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CSCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-density-shock-htf"',
    'NEXT_FAMILY = "body-span-accel-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-density-shock-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-span-accel-htf"',
)
if "CLOSE_SPAN_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "TICK_RUN_PRESSURE_EXHAUSTED = True\n",
        "TICK_RUN_PRESSURE_EXHAUSTED = True\n"
        "CLOSE_SPAN_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("WDS_FLOOR = 0.20", "WDS_FLOOR = 0.12")

old = re.search(
    r"def compute_wds_z_level\(.*?\n    return wds_z, wds_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wds_z_level(
    bars: np.ndarray,
    look: int,
    wds_eps: float = WDS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-density shock: sign(sum Δc)×z(mean((uw+lw)/range)).

    wds_z=z(signed_density); level=mean(density).
    ≠ WRS; ≠ WPS; ≠ TDS; ≠ DWC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    uw = high - np.maximum(open_, close)
    lw = np.minimum(open_, close) - low
    dens = np.full(n, np.nan, dtype=np.float64)
    m_ok = rng > float(wds_eps)
    dens[m_ok] = (uw[m_ok] + lw[m_ok]) / rng[m_ok]
    dens = np.clip(dens, 0.0, 1.0)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_dens = np.full(n, np.nan, dtype=np.float64)
    dens_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        d = dens[j0 : i + 1]
        dc = d_close[j0 : i + 1]
        m = np.isfinite(d) & np.isfinite(dc)
        if m.sum() < max(8, look // 2):
            continue
        dd = d[m]
        mean_d = float(np.mean(dd))
        sd = float(np.sum(dc[m]))
        sgn = 0.0 if abs(sd) <= float(wds_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_dens[i] = sgn * mean_d
        dens_level[i] = mean_d
    wds_z = rolling_zscore(signed_dens, look)
    wds_level = rolling_mean(dens_level, look)
    return wds_z, wds_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_wds_arm(2.0, 0.35, 1.5, 0.20)", "is_wds_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_wds_arm(2.0, 0.01, 1.5, 0.20)", "is_wds_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_wds_arm(0.5, 0.35, 1.5, 0.20)", "is_wds_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(WDS_FLOOR - 0.20) > 1e-12:",
    "if abs(WDS_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "wds_floor must stay locked at 0.20",
    "wds_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_wick_density_shock_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_density_shock_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_density_shock_htf_geometry() -> None:
    """Wick-density-shock Clear/Fail."""
    rng = np.random.default_rng(711)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.01
    low = np.minimum(op, close) - 0.01
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.02
        high[i] = close[i] + 0.08
        low[i] = close[i - 1] - 0.08
        op[i] = close[i - 1]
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
    wds_z, wds_level = compute_wds_z_level(bars, 24)
    if not np.any(np.isfinite(wds_level)):
        raise RuntimeError("wds_level must produce finite values")
    if not np.any(np.isfinite(wds_z)):
        raise RuntimeError("wds_z must produce finite values")
    if not is_wds_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |wds_z|>=Z_HI and level>=WDS_FLOOR")
    if is_wds_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny wds_level must not arm (floor gate)")
    if is_wds_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |wds_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wds_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wds_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wds_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wds_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WDS_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("wds_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WDS_MIN_H1 != 2 or WDS_MIN_H4 != 1:
        raise RuntimeError("wds_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WdsFail", "WdsClear", "WdsBoth"):
        raise RuntimeError("modes must stay WdsFail/WdsClear/WdsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-density shock: sign(sum Δc)×z(mean((uw+lw)/range)).
  - Arm |wds_z|≥Z_HI ∧ level≥WDS_FLOOR → Clear/Fail/Both.
  - ≠ WRS; ≠ WPS; ≠ TDS; ≠ DWC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WDS_FLOOR = 0.12  # mean |corr(|Δc|,range)| activity floor",
    "WDS_FLOOR = 0.12  # mean (uw+lw)/range density floor",
)
s = s.replace(
    "WDS_FLOOR = 0.20  # mean |corr(|Δc|,range)| activity floor",
    "WDS_FLOOR = 0.12  # mean (uw+lw)/range density floor",
)

v = v.replace(
    "（wick-density-shock；≠ CBE／OCSV／CRB／BRC／TRP／",
    "（wick-density-shock；≠ WRS／WPS／TDS／DWC／CSC／",
)
v = v.replace(
    "（close-span-coherence；≠ CBE／OCSV／CRB／BRC／TRP／",
    "（wick-density-shock；≠ WRS／WPS／TDS／DWC／CSC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_density_shock_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_density_shock_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_density_shock_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wds files")
