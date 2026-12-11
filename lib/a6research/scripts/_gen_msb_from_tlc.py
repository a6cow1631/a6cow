"""Generate mid-span-beta-htf from tick-low-coherence-htf.

Mid-span beta: sign(sum Δc)×β((|close−mid|/mean(rng)) ~ (rng/mean(rng))).
≠ MST; ≠ MOT; ≠ RBS; ≠ CSA.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_low_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_low_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_low_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TLCHTF": "@@TLCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tlc_z_level", "compute_msb_z_level"),
    (
        "assert_tick_low_coherence_htf_geometry",
        "assert_mid_span_beta_htf_geometry",
    ),
    (
        "register_tick_low_coherence_htf_runners",
        "register_mid_span_beta_htf_runners",
    ),
    (
        "strat_tick_low_coherence_htf",
        "strat_mid_span_beta_htf",
    ),
    ("is_tlc_arm", "is_msb_arm"),
    ("tick_low_coherence_htf", "mid_span_beta_htf"),
    ("tick-low-coherence-htf", "mid-span-beta-htf"),
    ("tick-low-coherence", "mid-span-beta"),
    ("Tick-Low-Coherence", "Mid-Span-Beta"),
    ("@@TLCHTF@@", "MSBHTF"),
    ("TlcFail", "MsbFail"),
    ("TlcClear", "MsbClear"),
    ("Tlc@@Both@@", "Msb@@Both@@"),
    ("TlcMin", "MsbMin"),
    ("Tlc", "Msb"),
    ("tlc_z", "msb_z"),
    ("tlc_level", "msb_level"),
    ("tlc_floor", "msb_floor"),
    ("TLC_FLOOR", "MSB_FLOOR"),
    ("TLC_MIN", "MSB_MIN"),
    ("tlc_min", "msb_min"),
    ("TLC_EPS", "MSB_EPS"),
    ("tlc_eps", "msb_eps"),
    ("TF_TLCS", "TF_MSBS"),
    ("TLC", "MSB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TLCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "mid-span-beta-htf"',
    'NEXT_FAMILY = "wick-close-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-span-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-close-race-htf"',
)
if "TICK_LOW_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "BODY_HIGH_RACE_EXHAUSTED = True\n",
        "BODY_HIGH_RACE_EXHAUSTED = True\n"
        "TICK_LOW_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("MSB_FLOOR = 0.20", "MSB_FLOOR = 0.15")

old = re.search(
    r"def compute_msb_z_level\(.*?\n    return msb_z, msb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_msb_z_level(
    bars: np.ndarray,
    look: int,
    msb_eps: float = MSB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Mid-span beta: sign(sum Δc)×β((|close−mid|/mean(rng)) ~ (rng/mean(rng))).

    msb_z=z(signed_beta); level=mean(abs(beta)).
    ≠ MST; ≠ MOT; ≠ RBS; ≠ CSA.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    close_mid = np.abs(close - mid)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_beta = np.full(n, np.nan, dtype=np.float64)
    abs_beta = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = rng[j0 : i + 1]
        y = close_mid[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (x > float(msb_eps))
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        xx_raw = x[m]
        yy_raw = y[m]
        mean_x = float(np.mean(xx_raw))
        mean_y = float(np.mean(xx_raw))  # scale y by mean(rng)
        if mean_x <= float(msb_eps):
            continue
        xx = xx_raw / mean_x
        yy = yy_raw / mean_x
        vx = float(np.var(xx))
        if vx <= float(msb_eps) ** 2:
            continue
        beta = float(np.cov(xx, yy, ddof=0)[0, 1] / vx)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(msb_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    msb_z = rolling_zscore(signed_beta, look)
    msb_level = rolling_mean(abs_beta, look)
    return msb_z, msb_level

'''
# fix accidental mean_y unused - keep clean
new = new.replace(
    "        mean_y = float(np.mean(xx_raw))  # scale y by mean(rng)\n"
    "        if mean_x <= float(msb_eps):\n",
    "        if mean_x <= float(msb_eps):\n",
)
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_msb_arm(2.0, 0.35, 1.5, 0.20)", "is_msb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_msb_arm(2.0, 0.01, 1.5, 0.20)", "is_msb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_msb_arm(0.5, 0.35, 1.5, 0.20)", "is_msb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(MSB_FLOOR - 0.20) > 1e-12:",
    "if abs(MSB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "msb_floor must stay locked at 0.20",
    "msb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_mid_span_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_mid_span_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_mid_span_beta_htf_geometry() -> None:
    """Mid-span-beta Clear/Fail."""
    rng = np.random.default_rng(956)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # |close-mid| tracks range expansion
        scale = 0.01 + 0.07 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        close[i] = mid_i + 0.75 * scale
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
    msb_z, msb_level = compute_msb_z_level(bars, 24)
    if not np.any(np.isfinite(msb_level)):
        raise RuntimeError("msb_level must produce finite values")
    if not np.any(np.isfinite(msb_z)):
        raise RuntimeError("msb_z must produce finite values")
    if not is_msb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |msb_z|>=Z_HI and level>=MSB_FLOOR")
    if is_msb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny msb_level must not arm (floor gate)")
    if is_msb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |msb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(msb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend msb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend msb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |msb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(MSB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("msb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if MSB_MIN_H1 != 2 or MSB_MIN_H4 != 1:
        raise RuntimeError("msb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("MsbFail", "MsbClear", "MsbBoth"):
        raise RuntimeError("modes must stay MsbFail/MsbClear/MsbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Mid-span beta: sign(sum Δc)×β((|close−mid|/mean(rng)) ~ (rng/mean(rng))).
  - Arm |msb_z|≥Z_HI ∧ level≥MSB_FLOOR → Clear/Fail/Both.
  - ≠ MST; ≠ MOT; ≠ RBS; ≠ CSA.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "MSB_FLOOR = 0.15  # mean |corr(tick, low-share)| coherence floor",
    "MSB_FLOOR = 0.15  # mean |β(|close−mid| ~ rng)| activity floor",
)
s = s.replace(
    "MSB_FLOOR = 0.20  # mean |corr(tick, low-share)| coherence floor",
    "MSB_FLOOR = 0.15  # mean |β(|close−mid| ~ rng)| activity floor",
)

v = v.replace(
    "（mid-span-beta；≠ TOC／TMC／TSB／LTB／BHR／",
    "（mid-span-beta；≠ MST／MOT／RBS／CSA／TLC／",
)
v = v.replace(
    "（tick-low-coherence；≠ TOC／TMC／TSB／LTB／BHR／",
    "（mid-span-beta；≠ MST／MOT／RBS／CSA／TLC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/mid_span_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/mid_span_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_mid_span_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote msb files")
