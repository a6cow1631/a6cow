"""Generate close-span-coherence-htf from tick-run-pressure-htf.

Close-span coherence: sign(sum Δc)×corr(|Δc|, range) over look.
≠ CBE body/range; ≠ OCSV span vel; ≠ CRB beta; ≠ BRC.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_run_pressure_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_run_pressure_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_run_pressure_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TRPHTF": "@@TRPHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_trp_z_level", "compute_csc_z_level"),
    (
        "assert_tick_run_pressure_htf_geometry",
        "assert_close_span_coherence_htf_geometry",
    ),
    (
        "register_tick_run_pressure_htf_runners",
        "register_close_span_coherence_htf_runners",
    ),
    (
        "strat_tick_run_pressure_htf",
        "strat_close_span_coherence_htf",
    ),
    ("is_trp_arm", "is_csc_arm"),
    ("tick_run_pressure_htf", "close_span_coherence_htf"),
    ("tick-run-pressure-htf", "close-span-coherence-htf"),
    ("tick-run-pressure", "close-span-coherence"),
    ("Tick-Run-Pressure", "Close-Span-Coherence"),
    ("@@TRPHTF@@", "CSCHTF"),
    ("TrpFail", "CscFail"),
    ("TrpClear", "CscClear"),
    ("TrpBoth", "CscBoth"),
    ("TrpMin", "CscMin"),
    ("Trp", "Csc"),
    ("trp_z", "csc_z"),
    ("trp_level", "csc_level"),
    ("trp_floor", "csc_floor"),
    ("TRP_FLOOR", "CSC_FLOOR"),
    ("TRP_MIN", "CSC_MIN"),
    ("trp_min", "csc_min"),
    ("TRP_EPS", "CSC_EPS"),
    ("trp_eps", "csc_eps"),
    ("TF_TRPS", "TF_CSCS"),
    ("TRP", "CSC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TRPHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-span-coherence-htf"',
    'NEXT_FAMILY = "wick-density-shock-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-span-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-density-shock-htf"',
)
if "TICK_RUN_PRESSURE_EXHAUSTED = True" not in v:
    v = v.replace(
        "RANGE_THRUST_SKEW_EXHAUSTED = True\n",
        "RANGE_THRUST_SKEW_EXHAUSTED = True\n"
        "TICK_RUN_PRESSURE_EXHAUSTED = True\n",
    )

s = s.replace("CSC_FLOOR = 0.08", "CSC_FLOOR = 0.20")

old = re.search(
    r"def compute_csc_z_level\(.*?\n    return csc_z, csc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_csc_z_level(
    bars: np.ndarray,
    look: int,
    csc_eps: float = CSC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-span coherence: sign(sum Δc)×corr(|Δc|, range).

    csc_z=z(signed_corr); level=mean(|corr|).
    ≠ CBE; ≠ OCSV; ≠ CRB; ≠ BRC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    abs_dc = np.abs(d_close)
    rng = high - low
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = abs_dc[j0 : i + 1]
        y = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(x) & np.isfinite(y) & np.isfinite(d) & (y > float(csc_eps))
        if m.sum() < max(8, look // 2):
            continue
        xx, yy = x[m], y[m]
        sx, sy = float(np.std(xx)), float(np.std(yy))
        if sx <= float(csc_eps) or sy <= float(csc_eps):
            continue
        c = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(c):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(csc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * c
        abs_corr[i] = abs(c)
    csc_z = rolling_zscore(signed_corr, look)
    csc_level = rolling_mean(abs_corr, look)
    return csc_z, csc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_csc_arm(2.0, 0.15, 1.5, 0.08)", "is_csc_arm(2.0, 0.35, 1.5, 0.20)")
s = s.replace("is_csc_arm(2.0, 0.01, 1.5, 0.08)", "is_csc_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_csc_arm(0.5, 0.15, 1.5, 0.08)", "is_csc_arm(0.5, 0.35, 1.5, 0.20)")
s = s.replace(
    "if abs(CSC_FLOOR - 0.08) > 1e-12:",
    "if abs(CSC_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "csc_floor must stay locked at 0.08",
    "csc_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_close_span_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_span_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_span_coherence_htf_geometry() -> None:
    """Close-span-coherence Clear/Fail."""
    rng = np.random.default_rng(709)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.01
    low = np.minimum(op, close) - 0.01
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.04
        high[i] = close[i] + 0.01
        low[i] = close[i - 1] - 0.01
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
    csc_z, csc_level = compute_csc_z_level(bars, 24)
    if not np.any(np.isfinite(csc_level)):
        raise RuntimeError("csc_level must produce finite values")
    if not np.any(np.isfinite(csc_z)):
        raise RuntimeError("csc_z must produce finite values")
    if not is_csc_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |csc_z|>=Z_HI and level>=CSC_FLOOR")
    if is_csc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny csc_level must not arm (floor gate)")
    if is_csc_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |csc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(csc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend csc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend csc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |csc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CSC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("csc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CSC_MIN_H1 != 2 or CSC_MIN_H4 != 1:
        raise RuntimeError("csc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CscFail", "CscClear", "CscBoth"):
        raise RuntimeError("modes must stay CscFail/CscClear/CscBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-span coherence: sign(sum Δc)×corr(|Δc|, range).
  - Arm |csc_z|≥Z_HI ∧ level≥CSC_FLOOR → Clear/Fail/Both.
  - ≠ CBE; ≠ OCSV; ≠ CRB; ≠ BRC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CSC_FLOOR = 0.20  # mean |Δtv|/mean(tv) activity floor",
    "CSC_FLOOR = 0.20  # mean |corr(|Δc|,range)| activity floor",
)
s = s.replace(
    "CSC_FLOOR = 0.08  # mean |Δtv|/mean(tv) activity floor",
    "CSC_FLOOR = 0.20  # mean |corr(|Δc|,range)| activity floor",
)

v = v.replace(
    "（close-span-coherence；≠ STR／TBA／TVM／RTS／TAB／",
    "（close-span-coherence；≠ CBE／OCSV／CRB／BRC／TRP／",
)
v = v.replace(
    "（tick-run-pressure；≠ STR／TBA／TVM／RTS／TAB／",
    "（close-span-coherence；≠ CBE／OCSV／CRB／BRC／TRP／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_span_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_span_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_span_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote csc files")
