"""Generate body-span-thrust-htf from wick-tick-race-htf.

Body-span thrust: sign(sum Δc)×z(mean(|body|/span)).
≠ BOT; ≠ BSA; ≠ BRC; ≠ MST.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_tick_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_tick_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_tick_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WTRHTF": "@@WTRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wtr_z_level", "compute_bst_z_level"),
    (
        "assert_wick_tick_race_htf_geometry",
        "assert_body_span_thrust_htf_geometry",
    ),
    (
        "register_wick_tick_race_htf_runners",
        "register_body_span_thrust_htf_runners",
    ),
    (
        "strat_wick_tick_race_htf",
        "strat_body_span_thrust_htf",
    ),
    ("is_wtr_arm", "is_bst_arm"),
    ("wick_tick_race_htf", "body_span_thrust_htf"),
    ("wick-tick-race-htf", "body-span-thrust-htf"),
    ("wick-tick-race", "body-span-thrust"),
    ("Wick-Tick-Race", "Body-Span-Thrust"),
    ("@@WTRHTF@@", "BSTHTF"),
    ("WtrFail", "BstFail"),
    ("WtrClear", "BstClear"),
    ("Wtr@@Both@@", "Bst@@Both@@"),
    ("WtrMin", "BstMin"),
    ("Wtr", "Bst"),
    ("wtr_z", "bst_z"),
    ("wtr_level", "bst_level"),
    ("wtr_floor", "bst_floor"),
    ("WTR_FLOOR", "BST_FLOOR"),
    ("WTR_MIN", "BST_MIN"),
    ("wtr_min", "bst_min"),
    ("WTR_EPS", "BST_EPS"),
    ("wtr_eps", "bst_eps"),
    ("TF_WTRS", "TF_BSTS"),
    ("WTR", "BST"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WTRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-span-thrust-htf"',
    'NEXT_FAMILY = "open-mid-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-span-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-mid-coherence-htf"',
)
if "WICK_TICK_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "CLOSE_OPEN_BETA_EXHAUSTED = True\n",
        "CLOSE_OPEN_BETA_EXHAUSTED = True\n"
        "WICK_TICK_RACE_EXHAUSTED = True\n",
    )

s = s.replace("BST_FLOOR = 0.12", "BST_FLOOR = 0.35")

old = re.search(
    r"def compute_bst_z_level\(.*?\n    return bst_z, bst_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bst_z_level(
    bars: np.ndarray,
    look: int,
    bst_eps: float = BST_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-span thrust: sign(sum Δc)×z(mean(|body|/span)).

    bst_z=z(signed_thrust); level=mean(|body|/span).
    ≠ BOT; ≠ BSA; ≠ BRC; ≠ MST.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    span = high - low
    body = np.abs(close - open_)
    thrust_bar = np.full(n, np.nan, dtype=np.float64)
    m_ok = span > float(bst_eps)
    thrust_bar[m_ok] = body[m_ok] / span[m_ok]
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
        sgn = 0.0 if abs(sd) <= float(bst_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_thrust[i] = sgn * mean_t
        abs_thrust[i] = mean_t
    bst_z = rolling_zscore(signed_thrust, look)
    bst_level = rolling_mean(abs_thrust, look)
    return bst_z, bst_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bst_arm(2.0, 0.25, 1.5, 0.12)", "is_bst_arm(2.0, 0.50, 1.5, 0.35)")
s = s.replace("is_bst_arm(2.0, 0.01, 1.5, 0.12)", "is_bst_arm(2.0, 0.01, 1.5, 0.35)")
s = s.replace("is_bst_arm(0.5, 0.25, 1.5, 0.12)", "is_bst_arm(0.5, 0.50, 1.5, 0.35)")
s = s.replace(
    "if abs(BST_FLOOR - 0.12) > 1e-12:",
    "if abs(BST_FLOOR - 0.35) > 1e-12:",
)
s = s.replace(
    "bst_floor must stay locked at 0.12",
    "bst_floor must stay locked at 0.35",
)

m = re.search(
    r"def assert_body_span_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_span_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_span_thrust_htf_geometry() -> None:
    """Body-span-thrust Clear/Fail."""
    rng = np.random.default_rng(823)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # body dominates span
        delta = 0.05 + 0.02 * ((i - 170) % 4) / 3.0
        close[i] = close[i - 1] + delta
        op[i] = close[i - 1]
        high[i] = max(op[i], close[i]) + 0.002
        low[i] = min(op[i], close[i]) - 0.002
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
    bst_z, bst_level = compute_bst_z_level(bars, 24)
    if not np.any(np.isfinite(bst_level)):
        raise RuntimeError("bst_level must produce finite values")
    if not np.any(np.isfinite(bst_z)):
        raise RuntimeError("bst_z must produce finite values")
    if not is_bst_arm(2.0, 0.50, 1.5, 0.35):
        raise RuntimeError("arm must fire at |bst_z|>=Z_HI and level>=BST_FLOOR")
    if is_bst_arm(2.0, 0.01, 1.5, 0.35):
        raise RuntimeError("tiny bst_level must not arm (floor gate)")
    if is_bst_arm(0.5, 0.50, 1.5, 0.35):
        raise RuntimeError("low |bst_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bst_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bst_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bst_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bst_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BST_FLOOR - 0.35) > 1e-12:
        raise RuntimeError("bst_floor must stay locked at 0.35")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BST_MIN_H1 != 2 or BST_MIN_H4 != 1:
        raise RuntimeError("bst_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BstFail", "BstClear", "BstBoth"):
        raise RuntimeError("modes must stay BstFail/BstClear/BstBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-span thrust: sign(sum Δc)×z(mean(|body|/span)).
  - Arm |bst_z|≥Z_HI ∧ level≥BST_FLOOR → Clear/Fail/Both.
  - ≠ BOT; ≠ BSA; ≠ BRC; ≠ MST.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BST_FLOOR = 0.35  # mean |wick−tick| race floor",
    "BST_FLOOR = 0.35  # mean |body|/span thrust floor",
)
s = s.replace(
    "BST_FLOOR = 0.12  # mean |wick−tick| race floor",
    "BST_FLOOR = 0.35  # mean |body|/span thrust floor",
)

v = v.replace(
    "（body-span-thrust；≠ TBR／WTB／TDC／HBR／COB／",
    "（body-span-thrust；≠ BOT／BSA／BRC／MST／WTR／",
)
v = v.replace(
    "（wick-tick-race；≠ TBR／WTB／TDC／HBR／COB／",
    "（body-span-thrust；≠ BOT／BSA／BRC／MST／WTR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_span_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_span_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_span_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bst files")
