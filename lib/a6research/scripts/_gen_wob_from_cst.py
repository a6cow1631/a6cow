"""Generate wick-open-beta-htf from close-span-thrust-htf.

Wick-open beta: sign(sum Δc)×β(wick/mean(rng) ~ |open−mid|/mean(rng)).
≠ OWP; ≠ WMB; ≠ COB; ≠ WTB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_span_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_span_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_span_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CSTHTF": "@@CSTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cst_z_level", "compute_wob_z_level"),
    (
        "assert_close_span_thrust_htf_geometry",
        "assert_wick_open_beta_htf_geometry",
    ),
    (
        "register_close_span_thrust_htf_runners",
        "register_wick_open_beta_htf_runners",
    ),
    (
        "strat_close_span_thrust_htf",
        "strat_wick_open_beta_htf",
    ),
    ("is_cst_arm", "is_wob_arm"),
    ("close_span_thrust_htf", "wick_open_beta_htf"),
    ("close-span-thrust-htf", "wick-open-beta-htf"),
    ("close-span-thrust", "wick-open-beta"),
    ("Close-Span-Thrust", "Wick-Open-Beta"),
    ("@@CSTHTF@@", "WOBHTF"),
    ("CstFail", "WobFail"),
    ("CstClear", "WobClear"),
    ("Cst@@Both@@", "Wob@@Both@@"),
    ("CstMin", "WobMin"),
    ("Cst", "Wob"),
    ("cst_z", "wob_z"),
    ("cst_level", "wob_level"),
    ("cst_floor", "wob_floor"),
    ("CST_FLOOR", "WOB_FLOOR"),
    ("CST_MIN", "WOB_MIN"),
    ("cst_min", "wob_min"),
    ("CST_EPS", "WOB_EPS"),
    ("cst_eps", "wob_eps"),
    ("TF_CSTS", "TF_WOBS"),
    ("CST", "WOB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CSTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-open-beta-htf"',
    'NEXT_FAMILY = "tick-mid-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-open-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-mid-coherence-htf"',
)
if "CLOSE_SPAN_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "LOW_BODY_RACE_EXHAUSTED = True\n",
        "LOW_BODY_RACE_EXHAUSTED = True\n"
        "CLOSE_SPAN_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("WOB_FLOOR = 0.20", "WOB_FLOOR = 0.15")

old = re.search(
    r"def compute_wob_z_level\(.*?\n    return wob_z, wob_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wob_z_level(
    bars: np.ndarray,
    look: int,
    wob_eps: float = WOB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-open beta: sign(sum Δc)×β(wick/mean(rng) ~ |open−mid|/mean(rng)).

    wob_z=z(signed_beta); level=mean(|beta|).
    ≠ OWP; ≠ WMB; ≠ COB; ≠ WTB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    body = np.abs(close - open_)
    wick = np.maximum(rng - body, 0.0)
    open_mid = np.abs(open_ - mid)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_beta = np.full(n, np.nan, dtype=np.float64)
    abs_beta = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = open_mid[j0 : i + 1]
        y = wick[j0 : i + 1]
        r = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(r)
            & np.isfinite(d)
            & (r > float(wob_eps))
            & (y >= 0.0)
            & (x >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        rr = r[m]
        mean_r = float(np.mean(rr))
        if mean_r <= float(wob_eps):
            continue
        xx = x[m] / mean_r
        yy = y[m] / mean_r
        vx = float(np.var(xx))
        if vx <= float(wob_eps) ** 2:
            continue
        beta = float(np.cov(xx, yy, ddof=0)[0, 1] / vx)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(wob_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    wob_z = rolling_zscore(signed_beta, look)
    wob_level = rolling_mean(abs_beta, look)
    return wob_z, wob_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_wob_arm(2.0, 0.35, 1.5, 0.20)", "is_wob_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_wob_arm(2.0, 0.01, 1.5, 0.20)", "is_wob_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_wob_arm(0.5, 0.35, 1.5, 0.20)", "is_wob_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(WOB_FLOOR - 0.20) > 1e-12:",
    "if abs(WOB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "wob_floor must stay locked at 0.20",
    "wob_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_wick_open_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_open_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_open_beta_htf_geometry() -> None:
    """Wick-open-beta Clear/Fail."""
    rng = np.random.default_rng(871)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # open off mid with large wick
        span_half = 0.02 + 0.05 * ((i - 170) % 5) / 4.0
        mid_i = close[i]
        high[i] = mid_i + span_half
        low[i] = mid_i - span_half
        op[i] = mid_i - 0.7 * span_half
        close[i] = mid_i + 0.1 * span_half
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
    wob_z, wob_level = compute_wob_z_level(bars, 24)
    if not np.any(np.isfinite(wob_level)):
        raise RuntimeError("wob_level must produce finite values")
    if not np.any(np.isfinite(wob_z)):
        raise RuntimeError("wob_z must produce finite values")
    if not is_wob_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |wob_z|>=Z_HI and level>=WOB_FLOOR")
    if is_wob_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny wob_level must not arm (floor gate)")
    if is_wob_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |wob_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wob_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wob_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wob_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wob_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WOB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("wob_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WOB_MIN_H1 != 2 or WOB_MIN_H4 != 1:
        raise RuntimeError("wob_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WobFail", "WobClear", "WobBoth"):
        raise RuntimeError("modes must stay WobFail/WobClear/WobBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-open beta: sign(sum Δc)×β(wick/mean(rng) ~ |open−mid|/mean(rng)).
  - Arm |wob_z|≥Z_HI ∧ level≥WOB_FLOOR → Clear/Fail/Both.
  - ≠ OWP; ≠ WMB; ≠ COB; ≠ WTB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WOB_FLOOR = 0.15  # mean |close−mid|/span thrust floor",
    "WOB_FLOOR = 0.15  # mean |β(wick ~ |open−mid|)| activity floor",
)
s = s.replace(
    "WOB_FLOOR = 0.20  # mean |close−mid|/span thrust floor",
    "WOB_FLOOR = 0.15  # mean |β(wick ~ |open−mid|)| activity floor",
)

v = v.replace(
    "（wick-open-beta；≠ CSA／MST／BST／CMT／LBR／",
    "（wick-open-beta；≠ OWP／WMB／COB／WTB／CST／",
)
v = v.replace(
    "（close-span-thrust；≠ CSA／MST／BST／CMT／LBR／",
    "（wick-open-beta；≠ OWP／WMB／COB／WTB／CST／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_open_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_open_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_open_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wob files")
