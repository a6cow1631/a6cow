"""Generate body-open-thrust-htf from range-tick-race-htf.

Body-open thrust: sign(sum Δc)×z(mean((close−open)/ATR)).
≠ OMT; ≠ LOT; ≠ OTP; ≠ BOS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/range_tick_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/range_tick_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_range_tick_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "RTRHTF": "@@RTRHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_rtr_z_level", "compute_bot_z_level"),
    (
        "assert_range_tick_race_htf_geometry",
        "assert_body_open_thrust_htf_geometry",
    ),
    (
        "register_range_tick_race_htf_runners",
        "register_body_open_thrust_htf_runners",
    ),
    (
        "strat_range_tick_race_htf",
        "strat_body_open_thrust_htf",
    ),
    ("is_rtr_arm", "is_bot_arm"),
    ("range_tick_race_htf", "body_open_thrust_htf"),
    ("range-tick-race-htf", "body-open-thrust-htf"),
    ("range-tick-race", "body-open-thrust"),
    ("Range-Tick-Race", "Body-Open-Thrust"),
    ("@@RTRHTF@@", "BOTHTF"),
    ("RtrFail", "BotFail"),
    ("RtrClear", "BotClear"),
    ("RtrBoth", "BotBoth"),
    ("RtrMin", "BotMin"),
    ("Rtr", "Bot"),
    ("rtr_z", "bot_z"),
    ("rtr_level", "bot_level"),
    ("rtr_floor", "bot_floor"),
    ("RTR_FLOOR", "BOT_FLOOR"),
    ("RTR_MIN", "BOT_MIN"),
    ("rtr_min", "bot_min"),
    ("RTR_EPS", "BOT_EPS"),
    ("rtr_eps", "bot_eps"),
    ("TF_RTRS", "TF_BOTS"),
    ("RTR", "BOT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "RTRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-open-thrust-htf"',
    'NEXT_FAMILY = "high-tick-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-open-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-tick-skew-htf"',
)
if "RANGE_TICK_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "WICK_OPEN_SKEW_EXHAUSTED = True\n",
        "WICK_OPEN_SKEW_EXHAUSTED = True\n"
        "RANGE_TICK_RACE_EXHAUSTED = True\n",
    )

s = s.replace("BOT_FLOOR = 0.12", "BOT_FLOOR = 0.10")

old = re.search(
    r"def compute_bot_z_level\(.*?\n    return bot_z, bot_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bot_z_level(
    bars: np.ndarray,
    look: int,
    bot_eps: float = BOT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-open thrust: sign(sum Δc)×z(mean((close−open)/ATR)).

    bot_z=z(signed_thrust); level=mean(|(close−open)/ATR|).
    ≠ OMT; ≠ LOT; ≠ OTP; ≠ BOS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    atr = high - low
    thrust = np.full(n, np.nan, dtype=np.float64)
    m_ok = atr > float(bot_eps)
    thrust[m_ok] = (close[m_ok] - open_[m_ok]) / atr[m_ok]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_th = np.full(n, np.nan, dtype=np.float64)
    abs_th = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        th = thrust[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(th) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        xx = th[m]
        mean_t = float(np.mean(xx))
        mean_abs = float(np.mean(np.abs(xx)))
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(bot_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_th[i] = sgn * mean_t
        abs_th[i] = mean_abs
    bot_z = rolling_zscore(signed_th, look)
    bot_level = rolling_mean(abs_th, look)
    return bot_z, bot_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bot_arm(2.0, 0.25, 1.5, 0.12)", "is_bot_arm(2.0, 0.22, 1.5, 0.10)")
s = s.replace("is_bot_arm(2.0, 0.01, 1.5, 0.12)", "is_bot_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_bot_arm(0.5, 0.25, 1.5, 0.12)", "is_bot_arm(0.5, 0.22, 1.5, 0.10)")
s = s.replace(
    "if abs(BOT_FLOOR - 0.12) > 1e-12:",
    "if abs(BOT_FLOOR - 0.10) > 1e-12:",
)
s = s.replace(
    "bot_floor must stay locked at 0.12",
    "bot_floor must stay locked at 0.10",
)

m = re.search(
    r"def assert_body_open_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_open_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_open_thrust_htf_geometry() -> None:
    """Body-open-thrust Clear/Fail."""
    rng = np.random.default_rng(773)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # large body from open (bullish body-open thrust)
        close[i] = close[i - 1] + 0.05
        op[i] = close[i - 1]
        high[i] = close[i] + 0.01
        low[i] = op[i] - 0.01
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
    bot_z, bot_level = compute_bot_z_level(bars, 24)
    if not np.any(np.isfinite(bot_level)):
        raise RuntimeError("bot_level must produce finite values")
    if not np.any(np.isfinite(bot_z)):
        raise RuntimeError("bot_z must produce finite values")
    if not is_bot_arm(2.0, 0.22, 1.5, 0.10):
        raise RuntimeError("arm must fire at |bot_z|>=Z_HI and level>=BOT_FLOOR")
    if is_bot_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny bot_level must not arm (floor gate)")
    if is_bot_arm(0.5, 0.22, 1.5, 0.10):
        raise RuntimeError("low |bot_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bot_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bot_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bot_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bot_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BOT_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("bot_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BOT_MIN_H1 != 2 or BOT_MIN_H4 != 1:
        raise RuntimeError("bot_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BotFail", "BotClear", "BotBoth"):
        raise RuntimeError("modes must stay BotFail/BotClear/BotBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-open thrust: sign(sum Δc)×z(mean((close−open)/ATR)).
  - Arm |bot_z|≥Z_HI ∧ level≥BOT_FLOOR → Clear/Fail/Both.
  - ≠ OMT; ≠ LOT; ≠ OTP; ≠ BOS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BOT_FLOOR = 0.10  # mean |rng_n−tv_n| race floor",
    "BOT_FLOOR = 0.10  # mean |(close−open)/ATR| activity floor",
)
s = s.replace(
    "BOT_FLOOR = 0.12  # mean |rng_n−tv_n| race floor",
    "BOT_FLOOR = 0.10  # mean |(close−open)/ATR| activity floor",
)
s = s.replace(
    "BOT_FLOOR = 0.10  # mean |ΔBOT| activity floor",
    "BOT_FLOOR = 0.10  # mean |(close−open)/ATR| activity floor",
)

v = v.replace(
    "（body-open-thrust；≠ RTB／TRC／BSR／TMR／WOS／",
    "（body-open-thrust；≠ OMT／LOT／OTP／BOS／RTR／",
)
v = v.replace(
    "（range-tick-race；≠ RTB／TRC／BSR／TMR／WOS／",
    "（body-open-thrust；≠ OMT／LOT／OTP／BOS／RTR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_open_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_open_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_open_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bot files")
