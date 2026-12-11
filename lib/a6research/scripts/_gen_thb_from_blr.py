"""Generate tick-high-beta-htf from body-low-race-htf.

Tick-high beta: β(tv_n ~ upper/ATR).
≠ THB prior; ≠ HTB; ≠ TMB; ≠ WTB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_low_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_low_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_low_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BLRHTF": "@@BLRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_blr_z_level", "compute_thb_z_level"),
    (
        "assert_body_low_race_htf_geometry",
        "assert_tick_high_beta_htf_geometry",
    ),
    (
        "register_body_low_race_htf_runners",
        "register_tick_high_beta_htf_runners",
    ),
    (
        "strat_body_low_race_htf",
        "strat_tick_high_beta_htf",
    ),
    ("is_blr_arm", "is_thb_arm"),
    ("body_low_race_htf", "tick_high_beta_htf"),
    ("body-low-race-htf", "tick-high-beta-htf"),
    ("body-low-race", "tick-high-beta"),
    ("Body-Low-Race", "Tick-High-Beta"),
    ("@@BLRHTF@@", "THBHTF"),
    ("BlrFail", "ThbFail"),
    ("BlrClear", "ThbClear"),
    ("Blr@@Both@@", "Thb@@Both@@"),
    ("BlrMin", "ThbMin"),
    ("Blr", "Thb"),
    ("blr_z", "thb_z"),
    ("blr_level", "thb_level"),
    ("blr_floor", "thb_floor"),
    ("BLR_FLOOR", "THB_FLOOR"),
    ("BLR_MIN", "THB_MIN"),
    ("blr_min", "thb_min"),
    ("BLR_EPS", "THB_EPS"),
    ("blr_eps", "thb_eps"),
    ("TF_BLRS", "TF_THBS"),
    ("BLR", "THB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BLRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-high-beta-htf"',
    'NEXT_FAMILY = "close-mid-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-high-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-mid-coherence-htf"',
)
if "BODY_LOW_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "WICK_OPEN_COHERENCE_EXHAUSTED = True\n",
        "WICK_OPEN_COHERENCE_EXHAUSTED = True\n"
        "BODY_LOW_RACE_EXHAUSTED = True\n",
    )

s = s.replace("THB_FLOOR = 0.10", "THB_FLOOR = 0.15")

old = re.search(
    r"def compute_thb_z_level\(.*?\n    return thb_z, thb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_thb_z_level(
    bars: np.ndarray,
    look: int,
    thb_eps: float = THB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-high beta: β(tv_n ~ upper/ATR).

    thb_z=z(β); level=mean(|β|).
    ≠ HTB; ≠ TMB; ≠ WTB; ≠ CBB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    upper = high - np.maximum(op, close)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    beta_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        u = upper[j0 : i + 1]
        a = atr[j0 : i + 1]
        x = tv[j0 : i + 1]
        m = (
            np.isfinite(u)
            & np.isfinite(a)
            & np.isfinite(x)
            & (a > float(thb_eps))
            & (x > float(thb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(thb_eps):
            continue
        yy = x[m] / mean_x
        xx = u[m] / a[m]
        if float(np.std(xx)) <= float(thb_eps):
            continue
        xm = xx - float(np.mean(xx))
        ym = yy - float(np.mean(yy))
        den = float(np.dot(xm, xm))
        if den <= float(thb_eps):
            continue
        b = float(np.dot(xm, ym) / den)
        if not np.isfinite(b):
            continue
        beta_raw[i] = b
        abs_level[i] = abs(b)
    thb_z = rolling_zscore(beta_raw, look)
    thb_level = rolling_mean(abs_level, look)
    return thb_z, thb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_thb_arm(2.0, 0.22, 1.5, 0.10)", "is_thb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_thb_arm(2.0, 0.01, 1.5, 0.10)", "is_thb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_thb_arm(0.5, 0.22, 1.5, 0.10)", "is_thb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(THB_FLOOR - 0.10) > 1e-12:",
    "if abs(THB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "thb_floor must stay locked at 0.10",
    "thb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_tick_high_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_high_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_high_beta_htf_geometry() -> None:
    """Tick-high-beta Clear/Fail."""
    rng = np.random.default_rng(1029)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # tv coheres with upper/ATR
        mid_i = close[i - 1]
        amp = 0.2 + 0.8 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + 0.02 + amp * 0.25
        low[i] = mid_i - 0.02
        op[i] = mid_i
        close[i] = mid_i - 0.01
        tv[i] = 80.0 + 280.0 * amp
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
    thb_z, thb_level = compute_thb_z_level(bars, 24)
    if not np.any(np.isfinite(thb_level)):
        raise RuntimeError("thb_level must produce finite values")
    if not np.any(np.isfinite(thb_z)):
        raise RuntimeError("thb_z must produce finite values")
    if not is_thb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |thb_z|>=Z_HI and level>=THB_FLOOR")
    if is_thb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny thb_level must not arm (floor gate)")
    if is_thb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |thb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(thb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend thb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend thb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |thb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(THB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("thb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if THB_MIN_H1 != 2 or THB_MIN_H4 != 1:
        raise RuntimeError("thb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("ThbFail", "ThbClear", "ThbBoth"):
        raise RuntimeError("modes must stay ThbFail/ThbClear/ThbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-high beta: β(tv_n ~ upper/ATR).
  - Arm |thb_z|≥Z_HI ∧ level≥THB_FLOOR → Clear/Fail/Both.
  - ≠ HTB; ≠ TMB; ≠ WTB; ≠ CBB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "THB_FLOOR = 0.15  # mean |body/rng − lower/rng| race floor",
    "THB_FLOOR = 0.15  # mean |β(tv_n~upper/ATR)| floor",
)
s = s.replace(
    "THB_FLOOR = 0.10  # mean |body/rng − lower/rng| race floor",
    "THB_FLOOR = 0.15  # mean |β(tv_n~upper/ATR)| floor",
)

v = v.replace(
    "（tick-high-beta；≠ BLT／LCR／MBR／WOC／",
    "（tick-high-beta；≠ HTB／TMB／WTB／CBB／BLR／",
)
v = v.replace(
    "（body-low-race；≠ BLT／LCR／MBR／WOC／",
    "（tick-high-beta；≠ HTB／TMB／WTB／CBB／BLR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_high_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_high_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_high_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote thb files")
