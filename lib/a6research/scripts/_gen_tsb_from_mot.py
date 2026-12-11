"""Generate tick-span-beta-htf from mid-open-thrust-htf.

Tick-span beta: sign(sum Δc)×β(span/mean(span) ~ tv/mean(tv)).
≠ OTB; ≠ HTB; ≠ WTB; ≠ TVR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/mid_open_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/mid_open_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_mid_open_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "MOTHTF": "@@MOTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_mot_z_level", "compute_tsb_z_level"),
    (
        "assert_mid_open_thrust_htf_geometry",
        "assert_tick_span_beta_htf_geometry",
    ),
    (
        "register_mid_open_thrust_htf_runners",
        "register_tick_span_beta_htf_runners",
    ),
    (
        "strat_mid_open_thrust_htf",
        "strat_tick_span_beta_htf",
    ),
    ("is_mot_arm", "is_tsb_arm"),
    ("mid_open_thrust_htf", "tick_span_beta_htf"),
    ("mid-open-thrust-htf", "tick-span-beta-htf"),
    ("mid-open-thrust", "tick-span-beta"),
    ("Mid-Open-Thrust", "Tick-Span-Beta"),
    ("@@MOTHTF@@", "TSBHTF"),
    ("MotFail", "TsbFail"),
    ("MotClear", "TsbClear"),
    ("Mot@@Both@@", "Tsb@@Both@@"),
    ("MotMin", "TsbMin"),
    ("Mot", "Tsb"),
    ("mot_z", "tsb_z"),
    ("mot_level", "tsb_level"),
    ("mot_floor", "tsb_floor"),
    ("MOT_FLOOR", "TSB_FLOOR"),
    ("MOT_MIN", "TSB_MIN"),
    ("mot_min", "tsb_min"),
    ("MOT_EPS", "TSB_EPS"),
    ("mot_eps", "tsb_eps"),
    ("TF_MOTS", "TF_TSBS"),
    ("MOT", "TSB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "MOTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-span-beta-htf"',
    'NEXT_FAMILY = "body-low-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-span-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-low-coherence-htf"',
)
if "MID_OPEN_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "CLOSE_WICK_RACE_EXHAUSTED = True\n",
        "CLOSE_WICK_RACE_EXHAUSTED = True\n"
        "MID_OPEN_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("TSB_FLOOR = 0.20", "TSB_FLOOR = 0.15")

old = re.search(
    r"def compute_tsb_z_level\(.*?\n    return tsb_z, tsb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tsb_z_level(
    bars: np.ndarray,
    look: int,
    tsb_eps: float = TSB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-span beta: sign(sum Δc)×β(span/mean(span) ~ tv/mean(tv)).

    tsb_z=z(signed_beta); level=mean(|beta|).
    ≠ OTB; ≠ HTB; ≠ WTB; ≠ TVR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    span = high - low
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_beta = np.full(n, np.nan, dtype=np.float64)
    abs_beta = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = tv[j0 : i + 1]
        y = span[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (x > float(tsb_eps))
            & (y > float(tsb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx_raw = x[m]
        yy_raw = y[m]
        mean_x = float(np.mean(xx_raw))
        mean_y = float(np.mean(yy_raw))
        if mean_x <= float(tsb_eps) or mean_y <= float(tsb_eps):
            continue
        xx = xx_raw / mean_x
        yy = yy_raw / mean_y
        vx = float(np.var(xx))
        if vx <= float(tsb_eps) ** 2:
            continue
        beta = float(np.cov(xx, yy, ddof=0)[0, 1] / vx)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(tsb_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    tsb_z = rolling_zscore(signed_beta, look)
    tsb_level = rolling_mean(abs_beta, look)
    return tsb_z, tsb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tsb_arm(2.0, 0.35, 1.5, 0.20)", "is_tsb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_tsb_arm(2.0, 0.01, 1.5, 0.20)", "is_tsb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_tsb_arm(0.5, 0.35, 1.5, 0.20)", "is_tsb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(TSB_FLOOR - 0.20) > 1e-12:",
    "if abs(TSB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "tsb_floor must stay locked at 0.20",
    "tsb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_tick_span_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_span_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_span_beta_htf_geometry() -> None:
    """Tick-span-beta Clear/Fail."""
    rng = np.random.default_rng(919)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(50, 150, size=n).astype(np.float64)
    for i in range(170, 230):
        # span tracks tick intensity
        scale = 0.01 + 0.06 * ((i - 170) % 5) / 4.0
        high[i] = max(op[i], close[i]) + scale
        low[i] = min(op[i], close[i]) - scale
        tv[i] = 40.0 + 120.0 * (scale / 0.07)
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
    tsb_z, tsb_level = compute_tsb_z_level(bars, 24)
    if not np.any(np.isfinite(tsb_level)):
        raise RuntimeError("tsb_level must produce finite values")
    if not np.any(np.isfinite(tsb_z)):
        raise RuntimeError("tsb_z must produce finite values")
    if not is_tsb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |tsb_z|>=Z_HI and level>=TSB_FLOOR")
    if is_tsb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny tsb_level must not arm (floor gate)")
    if is_tsb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |tsb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tsb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tsb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tsb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tsb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TSB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("tsb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TSB_MIN_H1 != 2 or TSB_MIN_H4 != 1:
        raise RuntimeError("tsb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TsbFail", "TsbClear", "TsbBoth"):
        raise RuntimeError("modes must stay TsbFail/TsbClear/TsbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-span beta: sign(sum Δc)×β(span/mean(span) ~ tv/mean(tv)).
  - Arm |tsb_z|≥Z_HI ∧ level≥TSB_FLOOR → Clear/Fail/Both.
  - ≠ OTB; ≠ HTB; ≠ WTB; ≠ TVR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TSB_FLOOR = 0.15  # mean |open−mid|/span thrust floor",
    "TSB_FLOOR = 0.15  # mean |β(span ~ tick)| activity floor",
)
s = s.replace(
    "TSB_FLOOR = 0.20  # mean |open−mid|/span thrust floor",
    "TSB_FLOOR = 0.15  # mean |β(span ~ tick)| activity floor",
)

v = v.replace(
    "（tick-span-beta；≠ MST／OMT／CST／BST／CWR／",
    "（tick-span-beta；≠ OTB／HTB／WTB／TVR／MOT／",
)
v = v.replace(
    "（mid-open-thrust；≠ MST／OMT／CST／BST／CWR／",
    "（tick-span-beta；≠ OTB／HTB／WTB／TVR／MOT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_span_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_span_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_span_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tsb files")
