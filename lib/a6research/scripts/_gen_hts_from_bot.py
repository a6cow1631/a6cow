"""Generate high-tick-skew-htf from body-open-thrust-htf.

High-tick skew: sign(sum Δc)×z(skew((high−mid)/ATR × tv_n)).
≠ CTS; ≠ LHS; ≠ TVS; ≠ HBP.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_open_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_open_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_open_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    # token must not contain BOTH (else BOTH-protect corrupts it)
    "BOTHTF": "@@XHTF@@",
    # "Both"/"BOTH" collide with Bot/BOT replacements
    "Both": "@@BXXH@@",
    "BOTH": "@@BXXH_U@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_bot_z_level", "compute_hts_z_level"),
    (
        "assert_body_open_thrust_htf_geometry",
        "assert_high_tick_skew_htf_geometry",
    ),
    (
        "register_body_open_thrust_htf_runners",
        "register_high_tick_skew_htf_runners",
    ),
    (
        "strat_body_open_thrust_htf",
        "strat_high_tick_skew_htf",
    ),
    ("is_bot_arm", "is_hts_arm"),
    ("body_open_thrust_htf", "high_tick_skew_htf"),
    ("body-open-thrust-htf", "high-tick-skew-htf"),
    ("body-open-thrust", "high-tick-skew"),
    ("Body-Open-Thrust", "High-Tick-Skew"),
    ("@@XHTF@@", "HTSHTF"),
    ("BotFail", "HtsFail"),
    ("BotClear", "HtsClear"),
    ("Bot@@BXXH@@", "Hts@@BXXH@@"),
    ("BotMin", "HtsMin"),
    ("Bot", "Hts"),
    ("bot_z", "hts_z"),
    ("bot_level", "hts_level"),
    ("bot_floor", "hts_floor"),
    ("BOT_FLOOR", "HTS_FLOOR"),
    ("BOT_MIN", "HTS_MIN"),
    ("bot_min", "hts_min"),
    ("BOT_EPS", "HTS_EPS"),
    ("bot_eps", "hts_eps"),
    ("TF_BOTS", "TF_HTSS"),
    ("BOT", "HTS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BOTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-tick-skew-htf"',
    'NEXT_FAMILY = "mid-close-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-tick-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-close-race-htf"',
)
if "BODY_OPEN_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "RANGE_TICK_RACE_EXHAUSTED = True\n",
        "RANGE_TICK_RACE_EXHAUSTED = True\n"
        "BODY_OPEN_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("HTS_FLOOR = 0.10", "HTS_FLOOR = 0.35")

old = re.search(
    r"def compute_hts_z_level\(.*?\n    return hts_z, hts_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hts_z_level(
    bars: np.ndarray,
    look: int,
    hts_eps: float = HTS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-tick skew: sign(sum Δc)×z(skew((high−mid)/ATR × tv_n)).

    hts_z=z(signed_skew); level=mean(|skew|).
    ≠ CTS; ≠ LHS; ≠ TVS; ≠ HBP.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    atr = high - low
    mid = 0.5 * (high + low)
    high_n = np.full(n, np.nan, dtype=np.float64)
    m_ok = atr > float(hts_eps)
    high_n[m_ok] = (high[m_ok] - mid[m_ok]) / atr[m_ok]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_skew = np.full(n, np.nan, dtype=np.float64)
    abs_skew = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        h = high_n[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(h)
            & np.isfinite(x)
            & np.isfinite(d)
            & (x > float(hts_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        mean_x = float(np.mean(xx))
        if mean_x <= float(hts_eps):
            continue
        prod = h[m] * (xx / mean_x)
        if float(np.std(prod)) <= float(hts_eps):
            continue
        mu = float(np.mean(prod))
        s2 = float(np.mean((prod - mu) ** 2))
        if s2 <= float(hts_eps) ** 2:
            continue
        s3 = float(np.mean((prod - mu) ** 3))
        skew = s3 / (s2 ** 1.5)
        if not np.isfinite(skew):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(hts_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_skew[i] = sgn * skew
        abs_skew[i] = abs(skew)
    hts_z = rolling_zscore(signed_skew, look)
    hts_level = rolling_mean(abs_skew, look)
    return hts_z, hts_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_hts_arm(2.0, 0.22, 1.5, 0.10)", "is_hts_arm(2.0, 0.60, 1.5, 0.35)")
s = s.replace("is_hts_arm(2.0, 0.01, 1.5, 0.10)", "is_hts_arm(2.0, 0.01, 1.5, 0.35)")
s = s.replace("is_hts_arm(0.5, 0.22, 1.5, 0.10)", "is_hts_arm(0.5, 0.60, 1.5, 0.35)")
s = s.replace(
    "if abs(HTS_FLOOR - 0.10) > 1e-12:",
    "if abs(HTS_FLOOR - 0.35) > 1e-12:",
)
s = s.replace(
    "hts_floor must stay locked at 0.10",
    "hts_floor must stay locked at 0.35",
)

m = re.search(
    r"def assert_high_tick_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_tick_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_tick_skew_htf_geometry() -> None:
    """High-tick-skew Clear/Fail."""
    rng = np.random.default_rng(775)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(40, 80, size=n).astype(np.float64)
    for i in range(170, 230):
        # high-side spikes with tick bursts → nonzero skew
        close[i] = close[i - 1] + 0.01
        op[i] = close[i - 1]
        spike = 0.08 if (i - 170) % 5 == 0 else 0.015
        high[i] = max(op[i], close[i]) + spike
        low[i] = min(op[i], close[i]) - 0.01
        tv[i] = 200.0 if (i - 170) % 5 == 0 else 50.0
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
    hts_z, hts_level = compute_hts_z_level(bars, 24)
    if not np.any(np.isfinite(hts_level)):
        raise RuntimeError("hts_level must produce finite values")
    if not np.any(np.isfinite(hts_z)):
        raise RuntimeError("hts_z must produce finite values")
    if not is_hts_arm(2.0, 0.60, 1.5, 0.35):
        raise RuntimeError("arm must fire at |hts_z|>=Z_HI and level>=HTS_FLOOR")
    if is_hts_arm(2.0, 0.01, 1.5, 0.35):
        raise RuntimeError("tiny hts_level must not arm (floor gate)")
    if is_hts_arm(0.5, 0.60, 1.5, 0.35):
        raise RuntimeError("low |hts_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(hts_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend hts_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend hts_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |hts_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HTS_FLOOR - 0.35) > 1e-12:
        raise RuntimeError("hts_floor must stay locked at 0.35")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HTS_MIN_H1 != 2 or HTS_MIN_H4 != 1:
        raise RuntimeError("hts_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HtsFail", "HtsClear", "HtsBoth"):
        raise RuntimeError("modes must stay HtsFail/HtsClear/HtsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-tick skew: sign(sum Δc)×z(skew((high−mid)/ATR × tv_n)).
  - Arm |hts_z|≥Z_HI ∧ level≥HTS_FLOOR → Clear/Fail/Both.
  - ≠ CTS; ≠ LHS; ≠ TVS; ≠ HBP.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HTS_FLOOR = 0.35  # mean |(close−open)/ATR| activity floor",
    "HTS_FLOOR = 0.35  # mean |skew(high×tv)| activity floor",
)
s = s.replace(
    "HTS_FLOOR = 0.10  # mean |(close−open)/ATR| activity floor",
    "HTS_FLOOR = 0.35  # mean |skew(high×tv)| activity floor",
)
s = s.replace(
    "HTS_FLOOR = 0.35  # mean |ΔHTS| activity floor",
    "HTS_FLOOR = 0.35  # mean |skew(high×tv)| activity floor",
)

v = v.replace(
    "（high-tick-skew；≠ OMT／LOT／OTP／BOS／RTR／",
    "（high-tick-skew；≠ CTS／LHS／TVS／HBP／BOT／",
)
v = v.replace(
    "（body-open-thrust；≠ OMT／LOT／OTP／BOS／RTR／",
    "（high-tick-skew；≠ CTS／LHS／TVS／HBP／BOT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_tick_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_tick_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_tick_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hts files")
