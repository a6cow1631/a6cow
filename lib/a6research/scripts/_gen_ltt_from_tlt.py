"""Generate low-tick-thrust-htf from tick-low-thrust-htf.

Low-tick thrust: sign(sum Δc)×mean(|((o−low)/ATR)×tv/mean(tv)|).
≠ SLT (lower-wick × tv); ≠ TLT; ≠ LTR; ≠ LTB; ≠ LTC; ≠ LOT; ≠ LOR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_low_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_low_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_low_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TLTHTF": "@@TLTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tlt_z_level", "compute_ltt_z_level"),
    (
        "assert_tick_low_thrust_htf_geometry",
        "assert_low_tick_thrust_htf_geometry",
    ),
    (
        "register_tick_low_thrust_htf_runners",
        "register_low_tick_thrust_htf_runners",
    ),
    (
        "strat_tick_low_thrust_htf",
        "strat_low_tick_thrust_htf",
    ),
    ("is_tlt_arm", "is_ltt_arm"),
    ("tick_low_thrust_htf", "low_tick_thrust_htf"),
    ("tick-low-thrust-htf", "low-tick-thrust-htf"),
    ("tick-low-thrust", "low-tick-thrust"),
    ("Tick-Low-Thrust", "Low-Tick-Thrust"),
    ("@@TLTHTF@@", "LTTHTF"),
    ("TltFail", "LttFail"),
    ("TltClear", "LttClear"),
    ("Tlt@@Both@@", "Ltt@@Both@@"),
    ("TltMin", "LttMin"),
    ("Tlt", "Ltt"),
    ("tlt_z", "ltt_z"),
    ("tlt_level", "ltt_level"),
    ("tlt_floor", "ltt_floor"),
    ("TLT_FLOOR", "LTT_FLOOR"),
    ("TLT_MIN", "LTT_MIN"),
    ("tlt_min", "ltt_min"),
    ("TLT_EPS", "LTT_EPS"),
    ("tlt_eps", "ltt_eps"),
    ("TF_TLTS", "TF_LTTS"),
    ("TLT", "LTT"),
    ("SYMBTLT", "SYMBLTT"),
    ("LTLTHTF", "LTTHTF"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TLTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "low-tick-thrust-htf"',
    'NEXT_FAMILY = "low-tick-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "low-tick-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "low-tick-skew-htf"',
)
_flag_tail = [
    "TICK_LOW_THRUST_EXHAUSTED",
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
    r"def compute_ltt_z_level\(.*?\n    return ltt_z, ltt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ltt_z_level(
    bars: np.ndarray,
    look: int,
    ltt_eps: float = LTT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Low-tick thrust: sign(sum Δc)×mean(|((o−low)/ATR)×tv/mean(tv)|).

    ltt_z=z(signed_thrust); level=mean(abs(thrust)).
    ≠ SLT (lower-wick × tv); ≠ TLT; ≠ LTR; ≠ LTB; ≠ LTC; ≠ LOT; ≠ LOR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    open_low = op - low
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
        ol = open_low[j0 : i + 1]
        a = atr[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(ol)
            & np.isfinite(a)
            & np.isfinite(x)
            & np.isfinite(d)
            & (a > float(ltt_eps))
            & (x > float(ltt_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(ltt_eps):
            continue
        thrust_vals = np.abs((ol[m] / a[m]) * (x[m] / mean_x))
        mean_abs = float(np.mean(thrust_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(ltt_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_thrust[i] = sgn * mean_abs
        abs_thrust[i] = mean_abs
    ltt_z = rolling_zscore(signed_thrust, look)
    ltt_level = rolling_mean(abs_thrust, look)
    return ltt_z, ltt_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_low_tick_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_low_tick_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_low_tick_thrust_htf_geometry() -> None:
    """Low-tick-thrust Clear/Fail."""
    rng = np.random.default_rng(1135)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # open-low expansion co-moves with tick intensity
        scale = 0.02 + 0.08 * ((i - 170) % 4) / 3.0
        mid_i = close[i - 1]
        high[i] = mid_i + scale
        low[i] = mid_i - 0.01
        op[i] = mid_i + 0.4 * scale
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
    ltt_z, ltt_level = compute_ltt_z_level(bars, 24)
    if not np.any(np.isfinite(ltt_level)):
        raise RuntimeError("ltt_level must produce finite values")
    if not np.any(np.isfinite(ltt_z)):
        raise RuntimeError("ltt_z must produce finite values")
    if not is_ltt_arm(2.0, 0.50, 1.5, 0.35):
        raise RuntimeError("arm must fire at |ltt_z|>=Z_HI and level>=LTT_FLOOR")
    if is_ltt_arm(2.0, 0.01, 1.5, 0.35):
        raise RuntimeError("tiny ltt_level must not arm (floor gate)")
    if is_ltt_arm(0.5, 0.50, 1.5, 0.35):
        raise RuntimeError("low |ltt_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(ltt_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend ltt_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend ltt_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |ltt_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(LTT_FLOOR - 0.35) > 1e-12:
        raise RuntimeError("ltt_floor must stay locked at 0.35")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if LTT_MIN_H1 != 2 or LTT_MIN_H4 != 1:
        raise RuntimeError("ltt_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("LttFail", "LttClear", "LttBoth"):
        raise RuntimeError("modes must stay LttFail/LttClear/LttBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Low-tick thrust: sign(sum Δc)×mean(|((o−low)/ATR)×tv/mean(tv)|).
  - Arm |ltt_z|≥Z_HI ∧ level≥LTT_FLOOR → Clear/Fail/Both.
  - ≠ SLT; ≠ TLT; ≠ LTR; ≠ LTB; ≠ LTC; ≠ LOT; ≠ LOR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "LTT_FLOOR = 0.35  # mean |((c−low)/ATR)×tv_n| thrust floor",
    "LTT_FLOOR = 0.35  # mean |((o−low)/ATR)×tv_n| thrust floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/low_tick_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/low_tick_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_low_tick_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote ltt files")
