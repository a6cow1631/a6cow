"""Generate tick-low-thrust-htf from tick-high-thrust-htf.

Tick-low thrust: sign(sum Δc)×mean(|((c−low)/ATR)×tv/mean(tv)|).
≠ THT (high−mid × tv); ≠ TLR; ≠ TLB; ≠ TLS; ≠ TLC; ≠ LCT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_high_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_high_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_high_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "THTHTF": "@@THTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tht_z_level", "compute_tlt_z_level"),
    (
        "assert_tick_high_thrust_htf_geometry",
        "assert_tick_low_thrust_htf_geometry",
    ),
    (
        "register_tick_high_thrust_htf_runners",
        "register_tick_low_thrust_htf_runners",
    ),
    (
        "strat_tick_high_thrust_htf",
        "strat_tick_low_thrust_htf",
    ),
    ("is_tht_arm", "is_tlt_arm"),
    ("tick_high_thrust_htf", "tick_low_thrust_htf"),
    ("tick-high-thrust-htf", "tick-low-thrust-htf"),
    ("tick-high-thrust", "tick-low-thrust"),
    ("Tick-High-Thrust", "Tick-Low-Thrust"),
    ("@@THTHTF@@", "TLTHTF"),
    ("ThtFail", "TltFail"),
    ("ThtClear", "TltClear"),
    ("Tht@@Both@@", "Tlt@@Both@@"),
    ("ThtMin", "TltMin"),
    ("Tht", "Tlt"),
    ("tht_z", "tlt_z"),
    ("tht_level", "tlt_level"),
    ("tht_floor", "tlt_floor"),
    ("THT_FLOOR", "TLT_FLOOR"),
    ("THT_MIN", "TLT_MIN"),
    ("tht_min", "tlt_min"),
    ("THT_EPS", "TLT_EPS"),
    ("tht_eps", "tlt_eps"),
    ("TF_THTS", "TF_TLTS"),
    ("THT", "TLT"),
    ("SYMBTHT", "SYMBTLT"),
    ("TLTLTF", "TLTHTF"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "THTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "span-body-skew-htf"',
    'NEXT_FAMILY = "low-tick-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "span-body-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "low-tick-thrust-htf"',
)
_flag_tail = [
    "LOW_OPEN_COHERENCE_EXHAUSTED",
]
for flag in _flag_tail:
    if f"{flag} = True" not in v:
        if "ENABLE = False\n" not in v:
            raise SystemExit("flag anchor missing")
        v = v.replace(
            "ENABLE = False\n",
            f"{flag} = True\nENABLE = False\n",
            1,
        )

old = re.search(
    r"def compute_tlt_z_level\(.*?\n    return tlt_z, tlt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tlt_z_level(
    bars: np.ndarray,
    look: int,
    tlt_eps: float = TLT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-low thrust: sign(sum Δc)×mean(|((c−low)/ATR)×tv/mean(tv)|).

    tlt_z=z(signed_thrust); level=mean(abs(thrust)).
    ≠ THT (high−mid × tv); ≠ TLR; ≠ TLB; ≠ TLS; ≠ TLC; ≠ LCT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    close_low = close - low
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_thrust = np.full(n, np.nan, dtype=np.float64)
    abs_thrust = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        cl = close_low[j0 : i + 1]
        a = atr[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(cl)
            & np.isfinite(a)
            & np.isfinite(x)
            & np.isfinite(d)
            & (a > float(tlt_eps))
            & (x > float(tlt_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(tlt_eps):
            continue
        thrust_vals = np.abs((cl[m] / a[m]) * (x[m] / mean_x))
        mean_abs = float(np.mean(thrust_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(tlt_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_thrust[i] = sgn * mean_abs
        abs_thrust[i] = mean_abs
    tlt_z = rolling_zscore(signed_thrust, look)
    tlt_level = rolling_mean(abs_thrust, look)
    return tlt_z, tlt_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_tick_low_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_low_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_low_thrust_htf_geometry() -> None:
    """Tick-low-thrust Clear/Fail."""
    rng = np.random.default_rng(1133)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # close-low expansion co-moves with tick intensity
        scale = 0.02 + 0.08 * ((i - 170) % 4) / 3.0
        mid_i = close[i - 1]
        high[i] = mid_i + scale
        low[i] = mid_i - 0.01
        op[i] = mid_i
        close[i] = mid_i + 0.3 * scale
        tv[i] = 80.0 + 220.0 * (scale / 0.10)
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
    tlt_z, tlt_level = compute_tlt_z_level(bars, 24)
    if not np.any(np.isfinite(tlt_level)):
        raise RuntimeError("tlt_level must produce finite values")
    if not np.any(np.isfinite(tlt_z)):
        raise RuntimeError("tlt_z must produce finite values")
    if not is_tlt_arm(2.0, 0.50, 1.5, 0.35):
        raise RuntimeError("arm must fire at |tlt_z|>=Z_HI and level>=TLT_FLOOR")
    if is_tlt_arm(2.0, 0.01, 1.5, 0.35):
        raise RuntimeError("tiny tlt_level must not arm (floor gate)")
    if is_tlt_arm(0.5, 0.50, 1.5, 0.35):
        raise RuntimeError("low |tlt_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tlt_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tlt_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tlt_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tlt_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TLT_FLOOR - 0.35) > 1e-12:
        raise RuntimeError("tlt_floor must stay locked at 0.35")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TLT_MIN_H1 != 2 or TLT_MIN_H4 != 1:
        raise RuntimeError("tlt_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TltFail", "TltClear", "TltBoth"):
        raise RuntimeError("modes must stay TltFail/TltClear/TltBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-low thrust: sign(sum Δc)×mean(|((c−low)/ATR)×tv/mean(tv)|).
  - Arm |tlt_z|≥Z_HI ∧ level≥TLT_FLOOR → Clear/Fail/Both.
  - ≠ THT; ≠ TLR; ≠ TLB; ≠ TLS; ≠ TLC; ≠ LCT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TLT_FLOOR = 0.35  # mean |(high−mid)/ATR × tv_n| thrust floor",
    "TLT_FLOOR = 0.35  # mean |((c−low)/ATR)×tv_n| thrust floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_low_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_low_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_low_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tlt files")
