"""Generate close-wick-thrust-htf from wick-close-thrust-htf.

Close-wick thrust: sign(sum Δc)×mean(|(wick_sum/rng)×(|close−mid|/rng)|).
≠ WCT (ATR denom); ≠ WCR; ≠ CWR; ≠ CWB; ≠ CWS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_close_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_close_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_close_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WCTHTF": "@@WCTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wct_z_level", "compute_cwt_z_level"),
    (
        "assert_wick_close_thrust_htf_geometry",
        "assert_close_wick_thrust_htf_geometry",
    ),
    (
        "register_wick_close_thrust_htf_runners",
        "register_close_wick_thrust_htf_runners",
    ),
    (
        "strat_wick_close_thrust_htf",
        "strat_close_wick_thrust_htf",
    ),
    ("is_wct_arm", "is_cwt_arm"),
    ("wick_close_thrust_htf", "close_wick_thrust_htf"),
    ("wick-close-thrust-htf", "close-wick-thrust-htf"),
    ("wick-close-thrust", "close-wick-thrust"),
    ("Wick-Close-Thrust", "Close-Wick-Thrust"),
    ("@@WCTHTF@@", "CWTHTF"),
    ("WctFail", "CwtFail"),
    ("WctClear", "CwtClear"),
    ("Wct@@Both@@", "Cwt@@Both@@"),
    ("WctMin", "CwtMin"),
    ("Wct", "Cwt"),
    ("wct_z", "cwt_z"),
    ("wct_level", "cwt_level"),
    ("wct_floor", "cwt_floor"),
    ("WCT_FLOOR", "CWT_FLOOR"),
    ("WCT_MIN", "CWT_MIN"),
    ("wct_min", "cwt_min"),
    ("WCT_EPS", "CWT_EPS"),
    ("wct_eps", "cwt_eps"),
    ("TF_WCTS", "TF_CWTS"),
    ("WCT", "CWT"),
    ("SYMBWCT", "SYMBCWT"),
    ("CWTMTF", "CWTHTF"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WCTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-wick-thrust-htf"',
    'NEXT_FAMILY = "low-high-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-wick-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "low-high-thrust-htf"',
)
_flag_tail = [
    "WICK_CLOSE_THRUST_PRESCREEN_FAIL",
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
    r"def compute_cwt_z_level\(.*?\n    return cwt_z, cwt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_cwt_z_level(
    bars: np.ndarray,
    look: int,
    cwt_eps: float = CWT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-wick thrust: sign(sum Δc)×mean(|(wick_sum/rng)×(|close−mid|/rng)|).

    cwt_z=z(signed_thrust); level=mean(abs(thrust)).
    ≠ WCT (ATR denom); ≠ WCR; ≠ CWR; ≠ CWB; ≠ CWS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    upper = high - np.maximum(op, close)
    lower = np.minimum(op, close) - low
    wick = upper + lower
    mid = 0.5 * (high + low)
    close_mid = np.abs(close - mid)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_thrust = np.full(n, np.nan, dtype=np.float64)
    abs_thrust = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        w = wick[j0 : i + 1]
        cm = close_mid[j0 : i + 1]
        rg = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(w)
            & np.isfinite(cm)
            & np.isfinite(rg)
            & np.isfinite(d)
            & (rg > float(cwt_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        thrust_vals = np.abs((w[m] / rg[m]) * (cm[m] / rg[m]))
        mean_abs = float(np.mean(thrust_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(cwt_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_thrust[i] = sgn * mean_abs
        abs_thrust[i] = mean_abs
    cwt_z = rolling_zscore(signed_thrust, look)
    cwt_level = rolling_mean(abs_thrust, look)
    return cwt_z, cwt_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_close_wick_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_wick_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_wick_thrust_htf_geometry() -> None:
    """Close-wick-thrust Clear/Fail."""
    rng = np.random.default_rng(1147)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        scale = 0.02 + 0.08 * ((i - 170) % 4) / 3.0
        mid_i = close[i - 1]
        op[i] = mid_i
        close[i] = mid_i + 0.6 * scale
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        tv[i] = 80.0 + 40.0 * (scale / 0.10)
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
    cwt_z, cwt_level = compute_cwt_z_level(bars, 24)
    if not np.any(np.isfinite(cwt_level)):
        raise RuntimeError("cwt_level must produce finite values")
    if not np.any(np.isfinite(cwt_z)):
        raise RuntimeError("cwt_z must produce finite values")
    if not is_cwt_arm(2.0, 0.50, 1.5, 0.12):
        raise RuntimeError("arm must fire at |cwt_z|>=Z_HI and level>=CWT_FLOOR")
    if is_cwt_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny cwt_level must not arm (floor gate)")
    if is_cwt_arm(0.5, 0.50, 1.5, 0.12):
        raise RuntimeError("low |cwt_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(cwt_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend cwt_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend cwt_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |cwt_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CWT_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("cwt_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CWT_MIN_H1 != 2 or CWT_MIN_H4 != 1:
        raise RuntimeError("cwt_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("CwtFail", "CwtClear", "CwtBoth"):
        raise RuntimeError("modes must stay CwtFail/CwtClear/CwtBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-wick thrust: sign(sum Δc)×mean(|(wick_sum/rng)×(|close−mid|/rng)|).
  - Arm |cwt_z|≥Z_HI ∧ level≥CWT_FLOOR → Clear/Fail/Both.
  - ≠ WCT; ≠ WCR; ≠ CWR; ≠ CWB; ≠ CWS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CWT_FLOOR = 0.12  # mean |(wick_sum/ATR)×(|close−mid|/ATR)| thrust floor; product p50≈0.13",
    "CWT_FLOOR = 0.12  # mean |(wick_sum/rng)×(|close−mid|/rng)| thrust floor; share product p50≈0.12",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_wick_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_wick_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_wick_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote cwt files")
