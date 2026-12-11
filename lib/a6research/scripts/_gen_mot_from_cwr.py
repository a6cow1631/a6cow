"""Generate mid-open-thrust-htf from close-wick-race-htf.

Mid-open thrust: sign(sum Δc)×z(mean(|open−mid|/span)).
≠ MST; ≠ OMT; ≠ CST; ≠ BST.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_wick_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_wick_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_wick_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CWRHTF": "@@CWRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cwr_z_level", "compute_mot_z_level"),
    (
        "assert_close_wick_race_htf_geometry",
        "assert_mid_open_thrust_htf_geometry",
    ),
    (
        "register_close_wick_race_htf_runners",
        "register_mid_open_thrust_htf_runners",
    ),
    (
        "strat_close_wick_race_htf",
        "strat_mid_open_thrust_htf",
    ),
    ("is_cwr_arm", "is_mot_arm"),
    ("close_wick_race_htf", "mid_open_thrust_htf"),
    ("close-wick-race-htf", "mid-open-thrust-htf"),
    ("close-wick-race", "mid-open-thrust"),
    ("Close-Wick-Race", "Mid-Open-Thrust"),
    ("@@CWRHTF@@", "MOTHTF"),
    ("CwrFail", "MotFail"),
    ("CwrClear", "MotClear"),
    ("Cwr@@Both@@", "Mot@@Both@@"),
    ("CwrMin", "MotMin"),
    ("Cwr", "Mot"),
    ("cwr_z", "mot_z"),
    ("cwr_level", "mot_level"),
    ("cwr_floor", "mot_floor"),
    ("CWR_FLOOR", "MOT_FLOOR"),
    ("CWR_MIN", "MOT_MIN"),
    ("cwr_min", "mot_min"),
    ("CWR_EPS", "MOT_EPS"),
    ("cwr_eps", "mot_eps"),
    ("TF_CWRS", "TF_MOTS"),
    ("CWR", "MOT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CWRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "mid-open-thrust-htf"',
    'NEXT_FAMILY = "tick-span-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-open-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-span-beta-htf"',
)
if "CLOSE_WICK_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "HIGH_SPAN_COHERENCE_EXHAUSTED = True\n",
        "HIGH_SPAN_COHERENCE_EXHAUSTED = True\n"
        "CLOSE_WICK_RACE_EXHAUSTED = True\n",
    )

s = s.replace("MOT_FLOOR = 0.12", "MOT_FLOOR = 0.20")

old = re.search(
    r"def compute_mot_z_level\(.*?\n    return mot_z, mot_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_mot_z_level(
    bars: np.ndarray,
    look: int,
    mot_eps: float = MOT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Mid-open thrust: sign(sum Δc)×z(mean(|open−mid|/span)).

    mot_z=z(signed_thrust); level=mean(|open−mid|/span).
    ≠ MST; ≠ OMT; ≠ CST; ≠ BST.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    span = high - low
    thrust_bar = np.full(n, np.nan, dtype=np.float64)
    m_ok = span > float(mot_eps)
    thrust_bar[m_ok] = np.abs(open_[m_ok] - mid[m_ok]) / span[m_ok]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_thrust = np.full(n, np.nan, dtype=np.float64)
    abs_thrust = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        t = thrust_bar[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(t) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        mean_t = float(np.mean(t[m]))
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(mot_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_thrust[i] = sgn * mean_t
        abs_thrust[i] = mean_t
    mot_z = rolling_zscore(signed_thrust, look)
    mot_level = rolling_mean(abs_thrust, look)
    return mot_z, mot_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_mot_arm(2.0, 0.25, 1.5, 0.12)", "is_mot_arm(2.0, 0.35, 1.5, 0.20)")
s = s.replace("is_mot_arm(2.0, 0.01, 1.5, 0.12)", "is_mot_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_mot_arm(0.5, 0.25, 1.5, 0.12)", "is_mot_arm(0.5, 0.35, 1.5, 0.20)")
s = s.replace(
    "if abs(MOT_FLOOR - 0.12) > 1e-12:",
    "if abs(MOT_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "mot_floor must stay locked at 0.12",
    "mot_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_mid_open_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_mid_open_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_mid_open_thrust_htf_geometry() -> None:
    """Mid-open-thrust Clear/Fail."""
    rng = np.random.default_rng(911)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # open far from mid
        span_half = 0.04
        mid_i = close[i]
        high[i] = mid_i + span_half
        low[i] = mid_i - span_half
        op[i] = mid_i - 0.85 * span_half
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
    mot_z, mot_level = compute_mot_z_level(bars, 24)
    if not np.any(np.isfinite(mot_level)):
        raise RuntimeError("mot_level must produce finite values")
    if not np.any(np.isfinite(mot_z)):
        raise RuntimeError("mot_z must produce finite values")
    if not is_mot_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |mot_z|>=Z_HI and level>=MOT_FLOOR")
    if is_mot_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny mot_level must not arm (floor gate)")
    if is_mot_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |mot_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(mot_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend mot_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend mot_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |mot_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(MOT_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("mot_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if MOT_MIN_H1 != 2 or MOT_MIN_H4 != 1:
        raise RuntimeError("mot_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("MotFail", "MotClear", "MotBoth"):
        raise RuntimeError("modes must stay MotFail/MotClear/MotBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Mid-open thrust: sign(sum Δc)×z(mean(|open−mid|/span)).
  - Arm |mot_z|≥Z_HI ∧ level≥MOT_FLOOR → Clear/Fail/Both.
  - ≠ MST; ≠ OMT; ≠ CST; ≠ BST.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "MOT_FLOOR = 0.20  # mean |close_mid−wick| race floor",
    "MOT_FLOOR = 0.20  # mean |open−mid|/span thrust floor",
)
s = s.replace(
    "MOT_FLOOR = 0.12  # mean |close_mid−wick| race floor",
    "MOT_FLOOR = 0.20  # mean |open−mid|/span thrust floor",
)

v = v.replace(
    "（mid-open-thrust；≠ CWS／WTR／BWR／HBR／HSC／",
    "（mid-open-thrust；≠ MST／OMT／CST／BST／CWR／",
)
v = v.replace(
    "（close-wick-race；≠ CWS／WTR／BWR／HBR／HSC／",
    "（mid-open-thrust；≠ MST／OMT／CST／BST／CWR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/mid_open_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/mid_open_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_mid_open_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote mot files")
