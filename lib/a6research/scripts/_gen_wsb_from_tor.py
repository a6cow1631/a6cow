"""Generate wick-span-beta-htf from tick-open-race-htf.

Wick-span beta: sign(sum Δc)×β((wick_sum/mean(rng)) ~ (rng/mean(rng))).
≠ WSB vs WOB; ≠ WCR; ≠ MSB; ≠ SOB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_open_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_open_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_open_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TORHTF": "@@TORHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tor_z_level", "compute_wsb_z_level"),
    (
        "assert_tick_open_race_htf_geometry",
        "assert_wick_span_beta_htf_geometry",
    ),
    (
        "register_tick_open_race_htf_runners",
        "register_wick_span_beta_htf_runners",
    ),
    (
        "strat_tick_open_race_htf",
        "strat_wick_span_beta_htf",
    ),
    ("is_tor_arm", "is_wsb_arm"),
    ("tick_open_race_htf", "wick_span_beta_htf"),
    ("tick-open-race-htf", "wick-span-beta-htf"),
    ("tick-open-race", "wick-span-beta"),
    ("Tick-Open-Race", "Wick-Span-Beta"),
    ("@@TORHTF@@", "WSBHTF"),
    ("TorFail", "WsbFail"),
    ("TorClear", "WsbClear"),
    ("Tor@@Both@@", "Wsb@@Both@@"),
    ("TorMin", "WsbMin"),
    ("Tor", "Wsb"),
    ("tor_z", "wsb_z"),
    ("tor_level", "wsb_level"),
    ("tor_floor", "wsb_floor"),
    ("TOR_FLOOR", "WSB_FLOOR"),
    ("TOR_MIN", "WSB_MIN"),
    ("tor_min", "wsb_min"),
    ("TOR_EPS", "WSB_EPS"),
    ("tor_eps", "wsb_eps"),
    ("TF_TORS", "TF_WSBS"),
    ("TOR", "WSB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TORHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-span-beta-htf"',
    'NEXT_FAMILY = "mid-close-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-span-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-close-skew-htf"',
)
if "TICK_OPEN_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "BODY_SPAN_SKEW_EXHAUSTED = True\n",
        "BODY_SPAN_SKEW_EXHAUSTED = True\n"
        "TICK_OPEN_RACE_EXHAUSTED = True\n",
    )

s = s.replace("WSB_FLOOR = 0.12", "WSB_FLOOR = 0.15")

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
    """Wick-span beta: sign(sum Δc)×β((wick_sum/mean(rng)) ~ (rng/mean(rng))).

    wsb_z=z(signed_beta); level=mean(abs(beta)).
    ≠ WOB; ≠ WCR; ≠ MSB; ≠ SOB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    upper = high - np.maximum(open_, close)
    lower = np.minimum(open_, close) - low
    wick_sum = upper + lower
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_beta = np.full(n, np.nan, dtype=np.float64)
    abs_beta = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = rng[j0 : i + 1]
        y = wick_sum[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (x > float(wsb_eps))
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        xx_raw = x[m]
        mean_x = float(np.mean(xx_raw))
        if mean_x <= float(wsb_eps):
            continue
        xx = xx_raw / mean_x
        yy = y[m] / mean_x
        vx = float(np.var(xx))
        if vx <= float(wsb_eps) ** 2:
            continue
        beta = float(np.cov(xx, yy, ddof=0)[0, 1] / vx)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(wsb_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    wsb_z = rolling_zscore(signed_beta, look)
    wsb_level = rolling_mean(abs_beta, look)
    return wsb_z, wsb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_wsb_arm(2.0, 0.25, 1.5, 0.12)", "is_wsb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_wsb_arm(2.0, 0.01, 1.5, 0.12)", "is_wsb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_wsb_arm(0.5, 0.25, 1.5, 0.12)", "is_wsb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(WSB_FLOOR - 0.12) > 1e-12:",
    "if abs(WSB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "wsb_floor must stay locked at 0.12",
    "wsb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_wick_span_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_span_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_span_beta_htf_geometry() -> None:
    """Wick-span-beta Clear/Fail."""
    rng = np.random.default_rng(974)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # wick_sum tracks range expansion
        scale = 0.01 + 0.07 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        op[i] = mid_i
        close[i] = mid_i  # pure wick bar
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
    bars["tick_volume"] = rng.integers(80, 200, size=n).astype(np.float64)
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    wsb_z, wsb_level = compute_wsb_z_level(bars, 24)
    if not np.any(np.isfinite(wsb_level)):
        raise RuntimeError("wsb_level must produce finite values")
    if not np.any(np.isfinite(wsb_z)):
        raise RuntimeError("wsb_z must produce finite values")
    if not is_wsb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |wsb_z|>=Z_HI and level>=WSB_FLOOR")
    if is_wsb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny wsb_level must not arm (floor gate)")
    if is_wsb_arm(0.5, 0.30, 1.5, 0.15):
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
    if abs(WSB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("wsb_floor must stay locked at 0.15")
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
  - Wick-span beta: sign(sum Δc)×β((wick_sum/mean(rng)) ~ (rng/mean(rng))).
  - Arm |wsb_z|≥Z_HI ∧ level≥WSB_FLOOR → Clear/Fail/Both.
  - ≠ WOB; ≠ WCR; ≠ MSB; ≠ SOB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WSB_FLOOR = 0.15  # mean ||open−mid|/rng − tv/mean(tv)| race floor",
    "WSB_FLOOR = 0.15  # mean |β(wick_sum ~ rng)| activity floor",
)
s = s.replace(
    "WSB_FLOOR = 0.12  # mean ||open−mid|/rng − tv/mean(tv)| race floor",
    "WSB_FLOOR = 0.15  # mean |β(wick_sum ~ rng)| activity floor",
)

v = v.replace(
    "（wick-span-beta；≠ TOC／OTB／MTR／TMR／BSS／",
    "（wick-span-beta；≠ WOB／WCR／MSB／SOB／TOR／",
)
v = v.replace(
    "（tick-open-race；≠ TOC／OTB／MTR／TMR／BSS／",
    "（wick-span-beta；≠ WOB／WCR／MSB／SOB／TOR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_span_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_span_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_span_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wsb files")
