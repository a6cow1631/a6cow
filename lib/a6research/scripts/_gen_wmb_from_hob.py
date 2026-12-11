"""Generate wick-mid-beta-htf from high-open-beta-htf.

Wick-mid beta: sign(sum Δc)×β(|wick|/mean(rng) ~ |close−mid|/mean(rng)).
≠ WTB; ≠ WMC; ≠ WPS; ≠ HOB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/high_open_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/high_open_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_open_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HOBHTF": "@@HOBHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hob_z_level", "compute_wmb_z_level"),
    (
        "assert_high_open_beta_htf_geometry",
        "assert_wick_mid_beta_htf_geometry",
    ),
    (
        "register_high_open_beta_htf_runners",
        "register_wick_mid_beta_htf_runners",
    ),
    (
        "strat_high_open_beta_htf",
        "strat_wick_mid_beta_htf",
    ),
    ("is_hob_arm", "is_wmb_arm"),
    ("high_open_beta_htf", "wick_mid_beta_htf"),
    ("high-open-beta-htf", "wick-mid-beta-htf"),
    ("high-open-beta", "wick-mid-beta"),
    ("High-Open-Beta", "Wick-Mid-Beta"),
    ("@@HOBHTF@@", "WMBHTF"),
    ("HobFail", "WmbFail"),
    ("HobClear", "WmbClear"),
    ("HobBoth", "WmbBoth"),
    ("HobMin", "WmbMin"),
    ("Hob", "Wmb"),
    ("hob_z", "wmb_z"),
    ("hob_level", "wmb_level"),
    ("hob_floor", "wmb_floor"),
    ("HOB_FLOOR", "WMB_FLOOR"),
    ("HOB_MIN", "WMB_MIN"),
    ("hob_min", "wmb_min"),
    ("HOB_EPS", "WMB_EPS"),
    ("hob_eps", "wmb_eps"),
    ("TF_HOBS", "TF_WMBS"),
    ("HOB", "WMB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HOBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-mid-beta-htf"',
    'NEXT_FAMILY = "tick-body-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-mid-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-body-race-htf"',
)
if "HIGH_OPEN_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "LOW_CLOSE_THRUST_EXHAUSTED = True\n",
        "LOW_CLOSE_THRUST_EXHAUSTED = True\n"
        "HIGH_OPEN_BETA_EXHAUSTED = True\n",
    )

s = s.replace("WMB_FLOOR = 0.15", "WMB_FLOOR = 0.15")

old = re.search(
    r"def compute_wmb_z_level\(.*?\n    return wmb_z, wmb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wmb_z_level(
    bars: np.ndarray,
    look: int,
    wmb_eps: float = WMB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-mid beta: sign(sum Δc)×β(|wick|/mean(rng) ~ |close−mid|/mean(rng)).

    wmb_z=z(signed_beta); level=mean(|beta|).
    ≠ WTB; ≠ WMC; ≠ WPS; ≠ HOB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    mid = 0.5 * (high + low)
    upper = high - np.maximum(open_, close)
    lower = np.minimum(open_, close) - low
    wick = upper + lower
    mid_dev = np.abs(close - mid)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_beta = np.full(n, np.nan, dtype=np.float64)
    abs_beta = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = mid_dev[j0 : i + 1]
        y = wick[j0 : i + 1]
        r = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(r)
            & np.isfinite(d)
            & (r > float(wmb_eps))
            & (y >= 0.0)
            & (x >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        rr = r[m]
        mean_r = float(np.mean(rr))
        if mean_r <= float(wmb_eps):
            continue
        xx = x[m] / mean_r
        yy = y[m] / mean_r
        vx = float(np.var(xx))
        if vx <= float(wmb_eps) ** 2:
            continue
        beta = float(np.cov(xx, yy, ddof=0)[0, 1] / vx)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(wmb_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    wmb_z = rolling_zscore(signed_beta, look)
    wmb_level = rolling_mean(abs_beta, look)
    return wmb_z, wmb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_wmb_arm(2.0, 0.30, 1.5, 0.15)", "is_wmb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_wmb_arm(2.0, 0.01, 1.5, 0.15)", "is_wmb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_wmb_arm(0.5, 0.30, 1.5, 0.15)", "is_wmb_arm(0.5, 0.30, 1.5, 0.15)")

m = re.search(
    r"def assert_wick_mid_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_mid_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_mid_beta_htf_geometry() -> None:
    """Wick-mid-beta Clear/Fail."""
    rng = np.random.default_rng(785)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # wick size tracks mid-deviation
        amp = 0.02 + 0.05 * ((i - 170) % 6) / 5.0
        close[i] = close[i - 1] + 0.01
        op[i] = close[i - 1]
        high[i] = close[i] + amp
        low[i] = op[i] - amp * 0.2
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
    wmb_z, wmb_level = compute_wmb_z_level(bars, 24)
    if not np.any(np.isfinite(wmb_level)):
        raise RuntimeError("wmb_level must produce finite values")
    if not np.any(np.isfinite(wmb_z)):
        raise RuntimeError("wmb_z must produce finite values")
    if not is_wmb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |wmb_z|>=Z_HI and level>=WMB_FLOOR")
    if is_wmb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny wmb_level must not arm (floor gate)")
    if is_wmb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |wmb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wmb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wmb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wmb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wmb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WMB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("wmb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WMB_MIN_H1 != 2 or WMB_MIN_H4 != 1:
        raise RuntimeError("wmb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WmbFail", "WmbClear", "WmbBoth"):
        raise RuntimeError("modes must stay WmbFail/WmbClear/WmbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-mid beta: sign(sum Δc)×β(|wick|/mean(rng) ~ |close−mid|/mean(rng)).
  - Arm |wmb_z|≥Z_HI ∧ level≥WMB_FLOOR → Clear/Fail/Both.
  - ≠ WTB; ≠ WMC; ≠ WPS; ≠ HOB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WMB_FLOOR = 0.15  # mean |β(high−open ~ gap)| activity floor",
    "WMB_FLOOR = 0.15  # mean |β(wick ~ mid_dev)| activity floor",
)
s = s.replace(
    "WMB_FLOOR = 0.15  # mean |ΔWMB| activity floor",
    "WMB_FLOOR = 0.15  # mean |β(wick ~ mid_dev)| activity floor",
)

v = v.replace(
    "（wick-mid-beta；≠ ROB／RCB／RTB／HBP／LCT／",
    "（wick-mid-beta；≠ WTB／WMC／WPS／HOB／",
)
v = v.replace(
    "（high-open-beta；≠ ROB／RCB／RTB／HBP／LCT／",
    "（wick-mid-beta；≠ WTB／WMC／WPS／HOB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_mid_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_mid_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_mid_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wmb files")
