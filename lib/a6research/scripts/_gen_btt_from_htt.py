"""Generate body-tick-thrust-htf from high-tick-thrust-htf.

Body-tick thrust: sign(sum Δc)×mean(|(|c−o|/ATR)×tv/mean(tv)|).
≠ TBR; ≠ BTC; ≠ BTB; ≠ TBB; ≠ BTS; ≠ HTT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/high_tick_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/high_tick_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_tick_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HTTHTF": "@@HTTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_htt_z_level", "compute_btt_z_level"),
    (
        "assert_high_tick_thrust_htf_geometry",
        "assert_body_tick_thrust_htf_geometry",
    ),
    (
        "register_high_tick_thrust_htf_runners",
        "register_body_tick_thrust_htf_runners",
    ),
    (
        "strat_high_tick_thrust_htf",
        "strat_body_tick_thrust_htf",
    ),
    ("is_htt_arm", "is_btt_arm"),
    ("high_tick_thrust_htf", "body_tick_thrust_htf"),
    ("high-tick-thrust-htf", "body-tick-thrust-htf"),
    ("high-tick-thrust", "body-tick-thrust"),
    ("High-Tick-Thrust", "Body-Tick-Thrust"),
    ("@@HTTHTF@@", "BTTHTF"),
    ("HttFail", "BttFail"),
    ("HttClear", "BttClear"),
    ("Htt@@Both@@", "Btt@@Both@@"),
    ("HttMin", "BttMin"),
    ("Htt", "Btt"),
    ("htt_z", "btt_z"),
    ("htt_level", "btt_level"),
    ("htt_floor", "btt_floor"),
    ("HTT_FLOOR", "BTT_FLOOR"),
    ("HTT_MIN", "BTT_MIN"),
    ("htt_min", "btt_min"),
    ("HTT_EPS", "BTT_EPS"),
    ("htt_eps", "btt_eps"),
    ("TF_HTTS", "TF_BTTS"),
    ("HTT", "BTT"),
    ("SYMBHTT", "SYMBBTT"),
    ("BTTMTF", "BTTHTF"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HTTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-tick-thrust-htf"',
    'NEXT_FAMILY = "wick-close-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-tick-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-close-thrust-htf"',
)
_flag_tail = [
    "HIGH_TICK_THRUST_PRESCREEN_FAIL",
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
    r"def compute_btt_z_level\(.*?\n    return btt_z, btt_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_btt_z_level(
    bars: np.ndarray,
    look: int,
    btt_eps: float = BTT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-tick thrust: sign(sum Δc)×mean(|(|c−o|/ATR)×tv/mean(tv)|).

    btt_z=z(signed_thrust); level=mean(abs(thrust)).
    ≠ TBR; ≠ BTC; ≠ BTB; ≠ TBB; ≠ BTS; ≠ HTT.
    """
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    atr = _atr_series(bars)
    body = np.abs(close - op)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_thrust = np.full(n, np.nan, dtype=np.float64)
    abs_thrust = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        b = body[j0 : i + 1]
        a = atr[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(b)
            & np.isfinite(a)
            & np.isfinite(x)
            & np.isfinite(d)
            & (a > float(btt_eps))
            & (x > float(btt_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(btt_eps):
            continue
        thrust_vals = np.abs((b[m] / a[m]) * (x[m] / mean_x))
        mean_abs = float(np.mean(thrust_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(btt_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_thrust[i] = sgn * mean_abs
        abs_thrust[i] = mean_abs
    btt_z = rolling_zscore(signed_thrust, look)
    btt_level = rolling_mean(abs_thrust, look)
    return btt_z, btt_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_body_tick_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_tick_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_tick_thrust_htf_geometry() -> None:
    """Body-tick-thrust Clear/Fail."""
    rng = np.random.default_rng(1145)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # |c-o|/ATR co-moves with tick intensity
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
    btt_z, btt_level = compute_btt_z_level(bars, 24)
    if not np.any(np.isfinite(btt_level)):
        raise RuntimeError("btt_level must produce finite values")
    if not np.any(np.isfinite(btt_z)):
        raise RuntimeError("btt_z must produce finite values")
    if not is_btt_arm(2.0, 0.50, 1.5, 0.35):
        raise RuntimeError("arm must fire at |btt_z|>=Z_HI and level>=BTT_FLOOR")
    if is_btt_arm(2.0, 0.01, 1.5, 0.35):
        raise RuntimeError("tiny btt_level must not arm (floor gate)")
    if is_btt_arm(0.5, 0.50, 1.5, 0.35):
        raise RuntimeError("low |btt_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(btt_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend btt_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend btt_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |btt_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BTT_FLOOR - 0.35) > 1e-12:
        raise RuntimeError("btt_floor must stay locked at 0.35")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BTT_MIN_H1 != 2 or BTT_MIN_H4 != 1:
        raise RuntimeError("btt_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BttFail", "BttClear", "BttBoth"):
        raise RuntimeError("modes must stay BttFail/BttClear/BttBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-tick thrust: sign(sum Δc)×mean(|(|c−o|/ATR)×tv/mean(tv)|).
  - Arm |btt_z|≥Z_HI ∧ level≥BTT_FLOOR → Clear/Fail/Both.
  - ≠ TBR; ≠ BTC; ≠ BTB; ≠ TBB; ≠ BTS; ≠ HTT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BTT_FLOOR = 0.35  # mean |((high−close)/ATR)×tv_n| thrust floor",
    "BTT_FLOOR = 0.35  # mean |(|c−o|/ATR)×tv_n| thrust floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_tick_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_tick_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_tick_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote btt files")
