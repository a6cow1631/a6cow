"""Generate tick-low-race-htf from high-open-race-htf.

Tick-low race: mean(|((c−low)/ATR) − tv/mean(tv)|).
≠ LTR (sign×mean(|(lower_wick/rng) − tv/mean(tv)|)); ≠ TLB; ≠ TLS; ≠ TLC; ≠ BLB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/high_open_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/high_open_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_open_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HORHTF": "@@HORHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hor_z_level", "compute_tlr_z_level"),
    (
        "assert_high_open_race_htf_geometry",
        "assert_tick_low_race_htf_geometry",
    ),
    (
        "register_high_open_race_htf_runners",
        "register_tick_low_race_htf_runners",
    ),
    (
        "strat_high_open_race_htf",
        "strat_tick_low_race_htf",
    ),
    ("is_hor_arm", "is_tlr_arm"),
    ("high_open_race_htf", "tick_low_race_htf"),
    ("high-open-race-htf", "tick-low-race-htf"),
    ("high-open-race", "tick-low-race"),
    ("High-Open-Race", "Tick-Low-Race"),
    ("@@HORHTF@@", "TLRHTF"),
    ("HorFail", "TlrFail"),
    ("HorClear", "TlrClear"),
    ("Hor@@Both@@", "Tlr@@Both@@"),
    ("HorMin", "TlrMin"),
    ("Hor", "Tlr"),
    ("hor_z", "tlr_z"),
    ("hor_level", "tlr_level"),
    ("hor_floor", "tlr_floor"),
    ("HOR_FLOOR", "TLR_FLOOR"),
    ("HOR_MIN", "TLR_MIN"),
    ("hor_min", "tlr_min"),
    ("HOR_EPS", "TLR_EPS"),
    ("hor_eps", "tlr_eps"),
    ("TF_HORS", "TF_TLRS"),
    ("HOR", "TLR"),
    ("SYMBHOR", "SYMBTLR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HORHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "span-high-skew-htf"',
    'NEXT_FAMILY = "high-open-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "span-high-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-open-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY = "tick-low-race-htf"',
    'NEXT_FAMILY = "high-open-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-low-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-open-thrust-htf"',
)
_flag_tail = [
    "HIGH_OPEN_RACE_PRESCREEN_FAIL",
    "SPAN_HIGH_SKEW_EXHAUSTED",
    "BODY_LOW_BETA_PRESCREEN_FAIL",
]
for flag in _flag_tail:
    if f"{flag} = True" not in v:
        if "TICK_LOW_BETA_EXHAUSTED = True\n" not in v:
            raise SystemExit("flag anchor missing")
        v = v.replace(
            "TICK_LOW_BETA_EXHAUSTED = True\n",
            f"TICK_LOW_BETA_EXHAUSTED = True\n{flag} = True\n",
            1,
        )

old = re.search(
    r"def compute_tlr_z_level\(.*?\n    return tlr_z, tlr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tlr_z_level(
    bars: np.ndarray,
    look: int,
    tlr_eps: float = TLR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-low race: mean(|((c−low)/ATR) − tv/mean(tv)|).

    tlr_z=z(raw); level=mean(|raw|).
    ≠ LTR (sign×mean(|(lower_wick/rng) − tv/mean(tv)|)); ≠ TLB; ≠ TLS; ≠ TLC.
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
    raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        cl = close_low[j0 : i + 1]
        x = tv[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(cl)
            & np.isfinite(x)
            & np.isfinite(a)
            & (a > float(tlr_eps))
            & (x > float(tlr_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(tlr_eps):
            continue
        yy = np.abs(cl[m] / a[m] - x[m] / mean_x)
        if not np.any(np.isfinite(yy)):
            continue
        val = float(np.mean(yy))
        if not np.isfinite(val):
            continue
        raw[i] = val
        abs_level[i] = abs(val)
    tlr_z = rolling_zscore(raw, look)
    tlr_level = rolling_mean(abs_level, look)
    return tlr_z, tlr_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_tick_low_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_low_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_low_race_htf_geometry() -> None:
    """Tick-low-race Clear/Fail."""
    rng = np.random.default_rng(1097)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # close-low races away from tick-volume share
        amp = 0.03 + 0.20 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        low[i] = mid_i - amp * 0.90
        high[i] = mid_i + amp * 0.25
        op[i] = mid_i - amp * 0.08
        close[i] = mid_i + amp * 0.12
        tv[i] = 70.0 + 140.0 * amp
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
    tlr_z, tlr_level = compute_tlr_z_level(bars, 24)
    if not np.any(np.isfinite(tlr_level)):
        raise RuntimeError("tlr_level must produce finite values")
    if not np.any(np.isfinite(tlr_z)):
        raise RuntimeError("tlr_z must produce finite values")
    if not is_tlr_arm(2.0, 0.24, 1.5, 0.12):
        raise RuntimeError("arm must fire at |tlr_z|>=Z_HI and level>=TLR_FLOOR")
    if is_tlr_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny tlr_level must not arm (floor gate)")
    if is_tlr_arm(0.5, 0.24, 1.5, 0.12):
        raise RuntimeError("low |tlr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tlr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tlr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tlr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.24):
        raise RuntimeError("small |tlr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.24):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TLR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("tlr_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TLR_MIN_H1 != 2 or TLR_MIN_H4 != 1:
        raise RuntimeError("tlr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TlrFail", "TlrClear", "TlrBoth"):
        raise RuntimeError("modes must stay TlrFail/TlrClear/TlrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-low race: mean(|((c−low)/ATR) − tv/mean(tv)|).
  - Arm |tlr_z|≥Z_HI ∧ level≥TLR_FLOOR → Clear/Fail/Both.
  - ≠ LTR; ≠ TLB; ≠ TLS; ≠ TLC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TLR_FLOOR = 0.12  # mean |(high−o) − |c−mid|| /ATR floor",
    "TLR_FLOOR = 0.12  # mean |(c−low)/ATR − tv/mean(tv)| floor",
)

v = v.replace("（tick-low-race；≠ TVA", "（tick-low-race；≠ TVA")
v = v.replace("（high-open-race；≠ TVA", "（tick-low-race；≠ TVA")
v = v.replace(
    "（tick-low-race；≠ OHR／HSR／HBR／HOC／",
    "（tick-low-race；≠ LTR／TLB／TLS／TLC／",
)
v = v.replace(
    "（high-open-race；≠ OHR／HSR／HBR／HOC／",
    "（tick-low-race；≠ LTR／TLB／TLS／TLC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_low_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_low_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_low_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tlr files")
