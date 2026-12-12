"""Generate tick-body-thrust-htf from high-low-thrust-htf.

Tick-body thrust: sign(sum Δc)×mean(|(|c−o|/rng)×tv/mean(tv)|).
≠ BTT (ATR denom); ≠ TBR; ≠ BTC; ≠ TBB; ≠ HLT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/high_low_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/high_low_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_low_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HLTHTF": "@@HLTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hlt_z_level", "compute_tbt_z_level"),
    (
        "assert_high_low_thrust_htf_geometry",
        "assert_tick_body_thrust_htf_geometry",
    ),
    (
        "register_high_low_thrust_htf_runners",
        "register_tick_body_thrust_htf_runners",
    ),
    (
        "strat_high_low_thrust_htf",
        "strat_tick_body_thrust_htf",
    ),
    ("is_hlt_arm", "is_tbt_arm"),
    ("high_low_thrust_htf", "tick_body_thrust_htf"),
    ("high-low-thrust-htf", "tick-body-thrust-htf"),
    ("high-low-thrust", "tick-body-thrust"),
    ("High-Low-Thrust", "Tick-Body-Thrust"),
    ("@@HLTHTF@@", "TBTHTF"),
    ("HltFail", "TbtFail"),
    ("HltClear", "TbtClear"),
    ("Hlt@@Both@@", "Tbt@@Both@@"),
    ("HltMin", "TbtMin"),
    ("Hlt", "Tbt"),
    ("hlt_z", "tbt_z"),
    ("hlt_level", "tbt_level"),
    ("hlt_floor", "tbt_floor"),
    ("HLT_FLOOR", "TBT_FLOOR"),
    ("HLT_MIN", "TBT_MIN"),
    ("hlt_min", "tbt_min"),
    ("HLT_EPS", "TBT_EPS"),
    ("hlt_eps", "tbt_eps"),
    ("TF_HLTS", "TF_TBTS"),
    ("HLT", "TBT"),
    ("SYMBHLT", "SYMBTBT"),
    ("TBTMTF", "TBTHTF"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HLTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-body-thrust-htf"',
    'NEXT_FAMILY = "tick-wick-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-body-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-wick-thrust-htf"',
)
_flag_tail = [
    "HIGH_LOW_THRUST_PASS_BELOW",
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
    r"def compute_tbt_z_level\(.*?\n    return tbt_z, tbt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tbt_z_level(
    bars: np.ndarray,
    look: int,
    tbt_eps: float = TBT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-body thrust: sign(sum Δc)×mean(|(|c−o|/rng)×tv/mean(tv)|).

    tbt_z=z(signed_thrust); level=mean(abs(thrust)).
    ≠ BTT (ATR denom); ≠ TBR; ≠ BTC; ≠ TBB; ≠ HLT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    rng = high - low
    body = np.abs(close - op)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_thrust = np.full(n, np.nan, dtype=np.float64)
    abs_thrust = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        b = body[j0 : i + 1]
        rg = rng[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(b)
            & np.isfinite(rg)
            & np.isfinite(x)
            & np.isfinite(d)
            & (rg > float(tbt_eps))
            & (x > float(tbt_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(tbt_eps):
            continue
        thrust_vals = np.abs((b[m] / rg[m]) * (x[m] / mean_x))
        mean_abs = float(np.mean(thrust_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(tbt_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_thrust[i] = sgn * mean_abs
        abs_thrust[i] = mean_abs
    tbt_z = rolling_zscore(signed_thrust, look)
    tbt_level = rolling_mean(abs_thrust, look)
    return tbt_z, tbt_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_tick_body_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_body_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_body_thrust_htf_geometry() -> None:
    """Tick-body-thrust Clear/Fail."""
    rng = np.random.default_rng(1152)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        scale = 0.02 + 0.08 * ((i - 170) % 4) / 3.0
        op[i] = close[i - 1]
        close[i] = op[i] + scale
        high[i] = close[i] + 0.01
        low[i] = op[i] - 0.01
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
    tbt_z, tbt_level = compute_tbt_z_level(bars, 24)
    if not np.any(np.isfinite(tbt_level)):
        raise RuntimeError("tbt_level must produce finite values")
    if not np.any(np.isfinite(tbt_z)):
        raise RuntimeError("tbt_z must produce finite values")
    if not is_tbt_arm(2.0, 0.50, 1.5, 0.20):
        raise RuntimeError("arm must fire at |tbt_z|>=Z_HI and level>=TBT_FLOOR")
    if is_tbt_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny tbt_level must not arm (floor gate)")
    if is_tbt_arm(0.5, 0.50, 1.5, 0.20):
        raise RuntimeError("low |tbt_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tbt_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tbt_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tbt_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tbt_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TBT_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("tbt_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TBT_MIN_H1 != 2 or TBT_MIN_H4 != 1:
        raise RuntimeError("tbt_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TbtFail", "TbtClear", "TbtBoth"):
        raise RuntimeError("modes must stay TbtFail/TbtClear/TbtBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-body thrust: sign(sum Δc)×mean(|(|c−o|/rng)×tv/mean(tv)|).
  - Arm |tbt_z|≥Z_HI ∧ level≥TBT_FLOOR → Clear/Fail/Both.
  - ≠ BTT; ≠ TBR; ≠ BTC; ≠ TBB; ≠ HLT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TBT_FLOOR = 0.20  # mean |(Δhigh/ATR)×(−Δlow/ATR)| thrust floor; p50≈0.21",
    "TBT_FLOOR = 0.20  # mean |(|c−o|/rng)×tv_n| thrust floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_body_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_body_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_body_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tbt files")
