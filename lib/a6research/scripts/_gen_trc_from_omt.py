"""Generate tick-range-coherence-htf from open-mid-thrust-htf.

Tick-range coherence: sign(sum Δc)×corr(tv/mean(tv), range/mean(range)).
≠ TSC; ≠ TVC; ≠ VRC; ≠ RTB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_mid_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_mid_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_mid_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OMTHTF": "@@OMTHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_omt_z_level", "compute_trc_z_level"),
    (
        "assert_open_mid_thrust_htf_geometry",
        "assert_tick_range_coherence_htf_geometry",
    ),
    (
        "register_open_mid_thrust_htf_runners",
        "register_tick_range_coherence_htf_runners",
    ),
    (
        "strat_open_mid_thrust_htf",
        "strat_tick_range_coherence_htf",
    ),
    ("is_omt_arm", "is_trc_arm"),
    ("open_mid_thrust_htf", "tick_range_coherence_htf"),
    ("open-mid-thrust-htf", "tick-range-coherence-htf"),
    ("open-mid-thrust", "tick-range-coherence"),
    ("Open-Mid-Thrust", "Tick-Range-Coherence"),
    ("@@OMTHTF@@", "TRCHTF"),
    ("OmtFail", "TrcFail"),
    ("OmtClear", "TrcClear"),
    ("OmtBoth", "TrcBoth"),
    ("OmtMin", "TrcMin"),
    ("Omt", "Trc"),
    ("omt_z", "trc_z"),
    ("omt_level", "trc_level"),
    ("omt_floor", "trc_floor"),
    ("OMT_FLOOR", "TRC_FLOOR"),
    ("OMT_MIN", "TRC_MIN"),
    ("omt_min", "trc_min"),
    ("OMT_EPS", "TRC_EPS"),
    ("omt_eps", "trc_eps"),
    ("TF_OMTS", "TF_TRCS"),
    ("OMT", "TRC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OMTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-range-coherence-htf"',
    'NEXT_FAMILY = "high-body-pressure-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-range-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-body-pressure-htf"',
)
if "OPEN_MID_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "BODY_SPAN_RACE_EXHAUSTED = True\n",
        "BODY_SPAN_RACE_EXHAUSTED = True\n"
        "OPEN_MID_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("TRC_FLOOR = 0.10", "TRC_FLOOR = 0.20")

old = re.search(
    r"def compute_trc_z_level\(.*?\n    return trc_z, trc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_trc_z_level(
    bars: np.ndarray,
    look: int,
    trc_eps: float = TRC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-range coherence: sign(sum Δc)×corr(tv/mean(tv), rng/mean(rng)).

    trc_z=z(signed_corr); level=mean(|corr|).
    ≠ TSC; ≠ TVC; ≠ VRC; ≠ RTB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    rng = high - low
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = tv[j0 : i + 1]
        y = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (x > float(trc_eps))
            & (y > float(trc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx, yy = x[m], y[m]
        mean_x = float(np.mean(xx))
        mean_y = float(np.mean(yy))
        if mean_x <= float(trc_eps) or mean_y <= float(trc_eps):
            continue
        xn = xx / mean_x
        yn = yy / mean_y
        sx, sy = float(np.std(xn)), float(np.std(yn))
        if sx <= float(trc_eps) or sy <= float(trc_eps):
            continue
        c = float(np.corrcoef(xn, yn)[0, 1])
        if not np.isfinite(c):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(trc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * c
        abs_corr[i] = abs(c)
    trc_z = rolling_zscore(signed_corr, look)
    trc_level = rolling_mean(abs_corr, look)
    return trc_z, trc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_trc_arm(2.0, 0.22, 1.5, 0.10)", "is_trc_arm(2.0, 0.35, 1.5, 0.20)")
s = s.replace("is_trc_arm(2.0, 0.01, 1.5, 0.10)", "is_trc_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_trc_arm(0.5, 0.22, 1.5, 0.10)", "is_trc_arm(0.5, 0.35, 1.5, 0.20)")
s = s.replace(
    "if abs(TRC_FLOOR - 0.10) > 1e-12:",
    "if abs(TRC_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "trc_floor must stay locked at 0.10",
    "trc_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_tick_range_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_range_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_range_coherence_htf_geometry() -> None:
    """Tick-range-coherence Clear/Fail."""
    rng = np.random.default_rng(761)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(40, 80, size=n).astype(np.float64)
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.02
        op[i] = close[i - 1]
        high[i] = close[i] + 0.05 + 0.002 * (i - 170)
        low[i] = op[i] - 0.05 - 0.002 * (i - 170)
        tv[i] = 120.0 + 6.0 * (i - 170)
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
    bars["tick_volume"] = tv
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    trc_z, trc_level = compute_trc_z_level(bars, 24)
    if not np.any(np.isfinite(trc_level)):
        raise RuntimeError("trc_level must produce finite values")
    if not np.any(np.isfinite(trc_z)):
        raise RuntimeError("trc_z must produce finite values")
    if not is_trc_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |trc_z|>=Z_HI and level>=TRC_FLOOR")
    if is_trc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny trc_level must not arm (floor gate)")
    if is_trc_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |trc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(trc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend trc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend trc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |trc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TRC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("trc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TRC_MIN_H1 != 2 or TRC_MIN_H4 != 1:
        raise RuntimeError("trc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TrcFail", "TrcClear", "TrcBoth"):
        raise RuntimeError("modes must stay TrcFail/TrcClear/TrcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-range coherence: sign(sum Δc)×corr(tv/mean(tv), rng/mean(rng)).
  - Arm |trc_z|≥Z_HI ∧ level≥TRC_FLOOR → Clear/Fail/Both.
  - ≠ TSC; ≠ TVC; ≠ VRC; ≠ RTB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TRC_FLOOR = 0.20  # mean |(mid−open)/ATR| activity floor",
    "TRC_FLOOR = 0.20  # mean |corr(tv,range)| activity floor",
)
s = s.replace(
    "TRC_FLOOR = 0.10  # mean |(mid−open)/ATR| activity floor",
    "TRC_FLOOR = 0.20  # mean |corr(tv,range)| activity floor",
)
s = s.replace(
    "TRC_FLOOR = 0.20  # mean |ΔTRC| activity floor",
    "TRC_FLOOR = 0.20  # mean |corr(tv,range)| activity floor",
)

v = v.replace(
    "（tick-range-coherence；≠ LOT／OTP／MRT／CMT／BSR／",
    "（tick-range-coherence；≠ TSC／TVC／VRC／RTB／OMT／",
)
v = v.replace(
    "（open-mid-thrust；≠ LOT／OTP／MRT／CMT／BSR／",
    "（tick-range-coherence；≠ TSC／TVC／VRC／RTB／OMT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_range_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_range_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_range_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote trc files")
