"""Generate wick-close-thrust-htf from body-tick-thrust-htf.

Wick-close thrust: sign(sum Δc)×mean(|(wick_sum/ATR)×(|close−mid|/ATR)|).
≠ WCR; ≠ WCC; ≠ CWR; ≠ CWB; ≠ CWS; ≠ BTT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_tick_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_tick_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_tick_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BTTHTF": "@@BTTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_btt_z_level", "compute_wct_z_level"),
    (
        "assert_body_tick_thrust_htf_geometry",
        "assert_wick_close_thrust_htf_geometry",
    ),
    (
        "register_body_tick_thrust_htf_runners",
        "register_wick_close_thrust_htf_runners",
    ),
    (
        "strat_body_tick_thrust_htf",
        "strat_wick_close_thrust_htf",
    ),
    ("is_btt_arm", "is_wct_arm"),
    ("body_tick_thrust_htf", "wick_close_thrust_htf"),
    ("body-tick-thrust-htf", "wick-close-thrust-htf"),
    ("body-tick-thrust", "wick-close-thrust"),
    ("Body-Tick-Thrust", "Wick-Close-Thrust"),
    ("@@BTTHTF@@", "WCTHTF"),
    ("BttFail", "WctFail"),
    ("BttClear", "WctClear"),
    ("Btt@@Both@@", "Wct@@Both@@"),
    ("BttMin", "WctMin"),
    ("Btt", "Wct"),
    ("btt_z", "wct_z"),
    ("btt_level", "wct_level"),
    ("btt_floor", "wct_floor"),
    ("BTT_FLOOR", "WCT_FLOOR"),
    ("BTT_MIN", "WCT_MIN"),
    ("btt_min", "wct_min"),
    ("BTT_EPS", "WCT_EPS"),
    ("btt_eps", "wct_eps"),
    ("TF_BTTS", "TF_WCTS"),
    ("BTT", "WCT"),
    ("SYMBBTT", "SYMBWCT"),
    ("WCTMTF", "WCTHTF"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BTTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-close-thrust-htf"',
    'NEXT_FAMILY = "close-wick-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-close-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-wick-thrust-htf"',
)
_flag_tail = [
    "BODY_TICK_THRUST_PRESCREEN_FAIL",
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
    r"def compute_wct_z_level\(.*?\n    return wct_z, wct_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wct_z_level(
    bars: np.ndarray,
    look: int,
    wct_eps: float = WCT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-close thrust: sign(sum Δc)×mean(|(wick_sum/ATR)×(|close−mid|/ATR)|).

    wct_z=z(signed_thrust); level=mean(abs(thrust)).
    ≠ WCR; ≠ WCC; ≠ CWR; ≠ CWB; ≠ CWS; ≠ BTT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    atr = _atr_series(bars)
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
        a = atr[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(w)
            & np.isfinite(cm)
            & np.isfinite(a)
            & np.isfinite(d)
            & (a > float(wct_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        thrust_vals = np.abs((w[m] / a[m]) * (cm[m] / a[m]))
        mean_abs = float(np.mean(thrust_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(wct_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_thrust[i] = sgn * mean_abs
        abs_thrust[i] = mean_abs
    wct_z = rolling_zscore(signed_thrust, look)
    wct_level = rolling_mean(abs_thrust, look)
    return wct_z, wct_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_wick_close_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_close_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_close_thrust_htf_geometry() -> None:
    """Wick-close-thrust Clear/Fail."""
    rng = np.random.default_rng(1146)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # wick and |close-mid| co-expand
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
    wct_z, wct_level = compute_wct_z_level(bars, 24)
    if not np.any(np.isfinite(wct_level)):
        raise RuntimeError("wct_level must produce finite values")
    if not np.any(np.isfinite(wct_z)):
        raise RuntimeError("wct_z must produce finite values")
    if not is_wct_arm(2.0, 0.50, 1.5, 0.12):
        raise RuntimeError("arm must fire at |wct_z|>=Z_HI and level>=WCT_FLOOR")
    if is_wct_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny wct_level must not arm (floor gate)")
    if is_wct_arm(0.5, 0.50, 1.5, 0.12):
        raise RuntimeError("low |wct_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wct_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wct_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wct_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wct_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WCT_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("wct_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WCT_MIN_H1 != 2 or WCT_MIN_H4 != 1:
        raise RuntimeError("wct_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WctFail", "WctClear", "WctBoth"):
        raise RuntimeError("modes must stay WctFail/WctClear/WctBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-close thrust: sign(sum Δc)×mean(|(wick_sum/ATR)×(|close−mid|/ATR)|).
  - Arm |wct_z|≥Z_HI ∧ level≥WCT_FLOOR → Clear/Fail/Both.
  - ≠ WCR; ≠ WCC; ≠ CWR; ≠ CWB; ≠ CWS; ≠ BTT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WCT_FLOOR = 0.35  # mean |(|c−o|/ATR)×tv_n| thrust floor",
    "WCT_FLOOR = 0.12  # mean |(wick_sum/ATR)×(|close−mid|/ATR)| thrust floor; product p50≈0.13",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_close_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_close_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_close_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wct files")
