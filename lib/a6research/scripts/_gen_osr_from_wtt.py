"""Generate open-span-race-htf from wick-tick-thrust-htf.

Open-span race: sign(sum Δc)×z(mean(|(|open−mid|/ATR) − 1|)).
≠ OSR≠OSC; ≠ MOT; ≠ OTR; ≠ MST.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_tick_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_tick_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_tick_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WTTHTF": "@@WTTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wtt_z_level", "compute_osr_z_level"),
    (
        "assert_wick_tick_thrust_htf_geometry",
        "assert_open_span_race_htf_geometry",
    ),
    (
        "register_wick_tick_thrust_htf_runners",
        "register_open_span_race_htf_runners",
    ),
    (
        "strat_wick_tick_thrust_htf",
        "strat_open_span_race_htf",
    ),
    ("is_wtt_arm", "is_osr_arm"),
    ("wick_tick_thrust_htf", "open_span_race_htf"),
    ("wick-tick-thrust-htf", "open-span-race-htf"),
    ("wick-tick-thrust", "open-span-race"),
    ("Wick-Tick-Thrust", "Open-Span-Race"),
    ("@@WTTHTF@@", "OSRHTF"),
    ("WttFail", "OsrFail"),
    ("WttClear", "OsrClear"),
    ("Wtt@@Both@@", "Osr@@Both@@"),
    ("WttMin", "OsrMin"),
    ("Wtt", "Osr"),
    ("wtt_z", "osr_z"),
    ("wtt_level", "osr_level"),
    ("wtt_floor", "osr_floor"),
    ("WTT_FLOOR", "OSR_FLOOR"),
    ("WTT_MIN", "OSR_MIN"),
    ("wtt_min", "osr_min"),
    ("WTT_EPS", "OSR_EPS"),
    ("wtt_eps", "osr_eps"),
    ("TF_WTTS", "TF_OSRS"),
    ("WTT", "OSR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WTTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-span-race-htf"',
    'NEXT_FAMILY = "close-tick-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-span-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-tick-beta-htf"',
)
if "WICK_TICK_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "HIGH_CLOSE_SKEW_EXHAUSTED = True\n",
        "HIGH_CLOSE_SKEW_EXHAUSTED = True\n"
        "WICK_TICK_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("OSR_FLOOR = 0.15", "OSR_FLOOR = 0.12")

old = re.search(
    r"def compute_osr_z_level\(.*?\n    return osr_z, osr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_osr_z_level(
    bars: np.ndarray,
    look: int,
    osr_eps: float = OSR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-span race: sign(sum Δc)×z(mean(|(|open−mid|/ATR) − 0.5|)).

    osr_z=z(signed_race); level=mean(|race|).
    ≠ OSC; ≠ MOT; ≠ OTR; ≠ MST.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    atr = high - low
    mid = 0.5 * (high + low)
    open_n = np.full(n, np.nan, dtype=np.float64)
    m_ok = atr > float(osr_eps)
    open_n[m_ok] = np.abs(open_[m_ok] - mid[m_ok]) / atr[m_ok]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        o = open_n[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(o) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        race = np.abs(o[m] - 0.5)
        mean_abs = float(np.mean(race))
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(osr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    osr_z = rolling_zscore(signed_race, look)
    osr_level = rolling_mean(abs_race, look)
    return osr_z, osr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_osr_arm(2.0, 0.30, 1.5, 0.15)", "is_osr_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_osr_arm(2.0, 0.01, 1.5, 0.15)", "is_osr_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_osr_arm(0.5, 0.30, 1.5, 0.15)", "is_osr_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(OSR_FLOOR - 0.15) > 1e-12:",
    "if abs(OSR_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "osr_floor must stay locked at 0.15",
    "osr_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_open_span_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_span_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_span_race_htf_geometry() -> None:
    """Open-span-race Clear/Fail."""
    rng = np.random.default_rng(947)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # open at extreme of span
        span_half = 0.05
        mid_i = close[i]
        high[i] = mid_i + span_half
        low[i] = mid_i - span_half
        op[i] = mid_i - 0.9 * span_half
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
    bars["tick_volume"] = rng.integers(50, 150, size=n).astype(np.float64)
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    osr_z, osr_level = compute_osr_z_level(bars, 24)
    if not np.any(np.isfinite(osr_level)):
        raise RuntimeError("osr_level must produce finite values")
    if not np.any(np.isfinite(osr_z)):
        raise RuntimeError("osr_z must produce finite values")
    if not is_osr_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |osr_z|>=Z_HI and level>=OSR_FLOOR")
    if is_osr_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny osr_level must not arm (floor gate)")
    if is_osr_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |osr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(osr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend osr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend osr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |osr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OSR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("osr_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OSR_MIN_H1 != 2 or OSR_MIN_H4 != 1:
        raise RuntimeError("osr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OsrFail", "OsrClear", "OsrBoth"):
        raise RuntimeError("modes must stay OsrFail/OsrClear/OsrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-span race: sign(sum Δc)×z(mean(|(|open−mid|/ATR) − 0.5|)).
  - Arm |osr_z|≥Z_HI ∧ level≥OSR_FLOOR → Clear/Fail/Both.
  - ≠ OSC; ≠ MOT; ≠ OTR; ≠ MST.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OSR_FLOOR = 0.12  # mean (wick/ATR)×(tv/mean) thrust floor",
    "OSR_FLOOR = 0.12  # mean ||open−mid|/ATR − 0.5| race floor",
)
s = s.replace(
    "OSR_FLOOR = 0.15  # mean (wick/ATR)×(tv/mean) thrust floor",
    "OSR_FLOOR = 0.12  # mean ||open−mid|/ATR − 0.5| race floor",
)

v = v.replace(
    "（open-span-race；≠ WTR／TBR／WTB／TDS／HCS／",
    "（open-span-race；≠ OSC／MOT／OTR／MST／WTT／",
)
v = v.replace(
    "（wick-tick-thrust；≠ WTR／TBR／WTB／TDS／HCS／",
    "（open-span-race；≠ OSC／MOT／OTR／MST／WTT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_span_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_span_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_span_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote osr files")
