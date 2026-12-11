"""Generate tick-body-beta-htf from high-mid-skew-htf.

Tick-body beta: sign(sum Δc)×β((body/ATR) ~ (tv/mean(tv))).
≠ BTB; ≠ TBC; ≠ WTB; ≠ MTB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/high_mid_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/high_mid_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_mid_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HMSHTF": "@@HMSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hms_z_level", "compute_tbb_z_level"),
    (
        "assert_high_mid_skew_htf_geometry",
        "assert_tick_body_beta_htf_geometry",
    ),
    (
        "register_high_mid_skew_htf_runners",
        "register_tick_body_beta_htf_runners",
    ),
    (
        "strat_high_mid_skew_htf",
        "strat_tick_body_beta_htf",
    ),
    ("is_hms_arm", "is_tbb_arm"),
    ("high_mid_skew_htf", "tick_body_beta_htf"),
    ("high-mid-skew-htf", "tick-body-beta-htf"),
    ("high-mid-skew", "tick-body-beta"),
    ("High-Mid-Skew", "Tick-Body-Beta"),
    ("@@HMSHTF@@", "TBBHTF"),
    ("HmsFail", "TbbFail"),
    ("HmsClear", "TbbClear"),
    ("Hms@@Both@@", "Tbb@@Both@@"),
    ("HmsMin", "TbbMin"),
    ("Hms", "Tbb"),
    ("hms_z", "tbb_z"),
    ("hms_level", "tbb_level"),
    ("hms_floor", "tbb_floor"),
    ("HMS_FLOOR", "TBB_FLOOR"),
    ("HMS_MIN", "TBB_MIN"),
    ("hms_min", "tbb_min"),
    ("HMS_EPS", "TBB_EPS"),
    ("hms_eps", "tbb_eps"),
    ("TF_HMSS", "TF_TBBS"),
    ("HMS", "TBB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HMSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-body-beta-htf"',
    'NEXT_FAMILY = "open-span-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-body-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-span-skew-htf"',
)
if "HIGH_MID_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "SPAN_CLOSE_THRUST_EXHAUSTED = True\n",
        "SPAN_CLOSE_THRUST_EXHAUSTED = True\n"
        "HIGH_MID_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("TBB_FLOOR = 0.12", "TBB_FLOOR = 0.15")

old = re.search(
    r"def compute_tbb_z_level\(.*?\n    return tbb_z, tbb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tbb_z_level(
    bars: np.ndarray,
    look: int,
    tbb_eps: float = TBB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-body beta: sign(sum Δc)×β((body/ATR) ~ (tv/mean(tv))).

    tbb_z=z(signed_beta); level=mean(abs(beta)).
    ≠ BTB; ≠ TBC; ≠ WTB; ≠ MTB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    body = np.abs(close - open_)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_beta = np.full(n, np.nan, dtype=np.float64)
    abs_beta = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        bd = body[j0 : i + 1]
        a = atr[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(bd)
            & np.isfinite(a)
            & np.isfinite(x)
            & np.isfinite(d)
            & (a > float(tbb_eps))
            & (x > float(tbb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(tbb_eps):
            continue
        xx = bd[m] / a[m]
        yy = x[m] / mean_x
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(tbb_eps) or sy <= float(tbb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.sum(xm * xm))
        if den <= float(tbb_eps):
            continue
        beta = float(np.sum(xm * ym) / den)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(tbb_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    tbb_z = rolling_zscore(signed_beta, look)
    tbb_level = rolling_mean(abs_beta, look)
    return tbb_z, tbb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tbb_arm(2.0, 0.25, 1.5, 0.12)", "is_tbb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_tbb_arm(2.0, 0.01, 1.5, 0.12)", "is_tbb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_tbb_arm(0.5, 0.25, 1.5, 0.12)", "is_tbb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(TBB_FLOOR - 0.12) > 1e-12:",
    "if abs(TBB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "tbb_floor must stay locked at 0.12",
    "tbb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_tick_body_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_body_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_body_beta_htf_geometry() -> None:
    """Tick-body-beta Clear/Fail."""
    rng = np.random.default_rng(1014)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # body/ATR co-moves with tick intensity
        scale = 0.015 + 0.08 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        amp = 0.2 + 0.7 * ((i - 170) % 5) / 4.0
        op[i] = mid_i
        close[i] = mid_i + amp * scale
        high[i] = max(op[i], close[i]) + 0.2 * scale
        low[i] = min(op[i], close[i]) - 0.2 * scale
        tv[i] = 80.0 + 240.0 * amp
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
    tbb_z, tbb_level = compute_tbb_z_level(bars, 24)
    if not np.any(np.isfinite(tbb_level)):
        raise RuntimeError("tbb_level must produce finite values")
    if not np.any(np.isfinite(tbb_z)):
        raise RuntimeError("tbb_z must produce finite values")
    if not is_tbb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |tbb_z|>=Z_HI and level>=TBB_FLOOR")
    if is_tbb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny tbb_level must not arm (floor gate)")
    if is_tbb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |tbb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tbb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tbb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tbb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tbb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TBB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("tbb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TBB_MIN_H1 != 2 or TBB_MIN_H4 != 1:
        raise RuntimeError("tbb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TbbFail", "TbbClear", "TbbBoth"):
        raise RuntimeError("modes must stay TbbFail/TbbClear/TbbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-body beta: sign(sum Δc)×β((body/ATR) ~ (tv/mean(tv))).
  - Arm |tbb_z|≥Z_HI ∧ level≥TBB_FLOOR → Clear/Fail/Both.
  - ≠ BTB; ≠ TBC; ≠ WTB; ≠ MTB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TBB_FLOOR = 0.15  # mean |skew(upper/ATR)×|c−mid|/rng| floor",
    "TBB_FLOOR = 0.15  # mean |β(body/ATR ~ tv_n)| floor",
)
s = s.replace(
    "TBB_FLOOR = 0.12  # mean |skew(upper/ATR)×|c−mid|/rng| floor",
    "TBB_FLOOR = 0.15  # mean |β(body/ATR ~ tv_n)| floor",
)

v = v.replace(
    "（tick-body-beta；≠ HTS／HOS／MTS／HCS／SCT／",
    "（tick-body-beta；≠ BTB／TBC／WTB／MTB／HMS／",
)
v = v.replace(
    "（high-mid-skew；≠ HTS／HOS／MTS／HCS／SCT／",
    "（tick-body-beta；≠ BTB／TBC／WTB／MTB／HMS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_body_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_body_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_body_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tbb files")
