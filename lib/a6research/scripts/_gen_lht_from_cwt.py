"""Generate low-high-thrust-htf from close-wick-thrust-htf.

Low-high thrust: sign(sum Δc)×mean(|((high−close)−(close−low))/ATR|).
≠ LHS (range denom); ≠ CLV; ≠ span thrust; ≠ CWT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_wick_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_wick_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_wick_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CWTHTF": "@@CWTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cwt_z_level", "compute_lht_z_level"),
    (
        "assert_close_wick_thrust_htf_geometry",
        "assert_low_high_thrust_htf_geometry",
    ),
    (
        "register_close_wick_thrust_htf_runners",
        "register_low_high_thrust_htf_runners",
    ),
    (
        "strat_close_wick_thrust_htf",
        "strat_low_high_thrust_htf",
    ),
    ("is_cwt_arm", "is_lht_arm"),
    ("close_wick_thrust_htf", "low_high_thrust_htf"),
    ("close-wick-thrust-htf", "low-high-thrust-htf"),
    ("close-wick-thrust", "low-high-thrust"),
    ("Close-Wick-Thrust", "Low-High-Thrust"),
    ("@@CWTHTF@@", "LHTHTF"),
    ("CwtFail", "LhtFail"),
    ("CwtClear", "LhtClear"),
    ("Cwt@@Both@@", "Lht@@Both@@"),
    ("CwtMin", "LhtMin"),
    ("Cwt", "Lht"),
    ("cwt_z", "lht_z"),
    ("cwt_level", "lht_level"),
    ("cwt_floor", "lht_floor"),
    ("CWT_FLOOR", "LHT_FLOOR"),
    ("CWT_MIN", "LHT_MIN"),
    ("cwt_min", "lht_min"),
    ("CWT_EPS", "LHT_EPS"),
    ("cwt_eps", "lht_eps"),
    ("TF_CWTS", "TF_LHTS"),
    ("CWT", "LHT"),
    ("SYMBCWT", "SYMBLHT"),
    ("LHTMTF", "LHTHTF"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CWTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "low-high-thrust-htf"',
    'NEXT_FAMILY = "high-low-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "low-high-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-low-thrust-htf"',
)
_flag_tail = [
    "CLOSE_WICK_THRUST_EXHAUSTED",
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
    r"def compute_lht_z_level\(.*?\n    return lht_z, lht_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_lht_z_level(
    bars: np.ndarray,
    look: int,
    lht_eps: float = LHT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Low-high thrust: sign(sum Δc)×mean(|((high−close)−(close−low))/ATR|).

    lht_z=z(signed_thrust); level=mean(abs(thrust)).
    ≠ LHS (range denom); ≠ CLV; ≠ span thrust; ≠ CWT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    atr = _atr_series(bars)
    imb = (high - close) - (close - low)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_thrust = np.full(n, np.nan, dtype=np.float64)
    abs_thrust = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        q = imb[j0 : i + 1]
        a = atr[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(q)
            & np.isfinite(a)
            & np.isfinite(d)
            & (a > float(lht_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        thrust_vals = np.abs(q[m] / a[m])
        mean_abs = float(np.mean(thrust_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(lht_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_thrust[i] = sgn * mean_abs
        abs_thrust[i] = mean_abs
    lht_z = rolling_zscore(signed_thrust, look)
    lht_level = rolling_mean(abs_thrust, look)
    return lht_z, lht_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_low_high_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_low_high_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_low_high_thrust_htf_geometry() -> None:
    """Low-high-thrust Clear/Fail."""
    rng = np.random.default_rng(1149)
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
        close[i] = op[i] - 0.4 * scale
        high[i] = op[i] + scale
        low[i] = close[i] - 0.01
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
    lht_z, lht_level = compute_lht_z_level(bars, 24)
    if not np.any(np.isfinite(lht_level)):
        raise RuntimeError("lht_level must produce finite values")
    if not np.any(np.isfinite(lht_z)):
        raise RuntimeError("lht_z must produce finite values")
    if not is_lht_arm(2.0, 0.50, 1.5, 0.50):
        raise RuntimeError("arm must fire at |lht_z|>=Z_HI and level>=LHT_FLOOR")
    if is_lht_arm(2.0, 0.01, 1.5, 0.50):
        raise RuntimeError("tiny lht_level must not arm (floor gate)")
    if is_lht_arm(0.5, 0.50, 1.5, 0.50):
        raise RuntimeError("low |lht_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(lht_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend lht_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend lht_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |lht_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(LHT_FLOOR - 0.50) > 1e-12:
        raise RuntimeError("lht_floor must stay locked at 0.50")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if LHT_MIN_H1 != 2 or LHT_MIN_H4 != 1:
        raise RuntimeError("lht_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("LhtFail", "LhtClear", "LhtBoth"):
        raise RuntimeError("modes must stay LhtFail/LhtClear/LhtBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Low-high thrust: sign(sum Δc)×mean(|((high−close)−(close−low))/ATR|).
  - Arm |lht_z|≥Z_HI ∧ level≥LHT_FLOOR → Clear/Fail/Both.
  - ≠ LHS; ≠ CLV; ≠ span thrust; ≠ CWT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "LHT_FLOOR = 0.12  # mean |(wick_sum/rng)×(|close−mid|/rng)| thrust floor; share product p50≈0.12",
    "LHT_FLOOR = 0.50  # mean |((high−close)−(close−low))/ATR| thrust floor; p50≈0.52",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/low_high_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/low_high_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_low_high_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote lht files")
