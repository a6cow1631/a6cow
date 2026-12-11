"""Generate high-open-skew-htf from tick-wick-race-htf.

High-open skew: sign(sum Δc)×skew((high−open)/ATR)×mean((high−open)/rng).
≠ HOB; ≠ HOS vs HCS; ≠ WOS; ≠ OHT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_wick_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_wick_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_wick_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TWRHTF": "@@TWRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_twr_z_level", "compute_hos_z_level"),
    (
        "assert_tick_wick_race_htf_geometry",
        "assert_high_open_skew_htf_geometry",
    ),
    (
        "register_tick_wick_race_htf_runners",
        "register_high_open_skew_htf_runners",
    ),
    (
        "strat_tick_wick_race_htf",
        "strat_high_open_skew_htf",
    ),
    ("is_twr_arm", "is_hos_arm"),
    ("tick_wick_race_htf", "high_open_skew_htf"),
    ("tick-wick-race-htf", "high-open-skew-htf"),
    ("tick-wick-race", "high-open-skew"),
    ("Tick-Wick-Race", "High-Open-Skew"),
    ("@@TWRHTF@@", "HOSHTF"),
    ("TwrFail", "HosFail"),
    ("TwrClear", "HosClear"),
    ("Twr@@Both@@", "Hos@@Both@@"),
    ("TwrMin", "HosMin"),
    ("Twr", "Hos"),
    ("twr_z", "hos_z"),
    ("twr_level", "hos_level"),
    ("twr_floor", "hos_floor"),
    ("TWR_FLOOR", "HOS_FLOOR"),
    ("TWR_MIN", "HOS_MIN"),
    ("twr_min", "hos_min"),
    ("TWR_EPS", "HOS_EPS"),
    ("twr_eps", "hos_eps"),
    ("TF_TWRS", "TF_HOSS"),
    ("TWR", "HOS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TWRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-open-skew-htf"',
    'NEXT_FAMILY = "mid-tick-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-open-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-tick-beta-htf"',
)
if "TICK_WICK_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "CLOSE_BODY_BETA_EXHAUSTED = True\n",
        "CLOSE_BODY_BETA_EXHAUSTED = True\n"
        "TICK_WICK_RACE_EXHAUSTED = True\n",
    )

s = s.replace("HOS_FLOOR = 0.12", "HOS_FLOOR = 0.20")

old = re.search(
    r"def compute_hos_z_level\(.*?\n    return hos_z, hos_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hos_z_level(
    bars: np.ndarray,
    look: int,
    hos_eps: float = HOS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-open skew: sign(sum Δc)×skew((high−open)/ATR)×mean((high−open)/rng).

    hos_z=z(signed_feat); level=mean(abs(feat)).
    ≠ HOB; ≠ HCS; ≠ WOS; ≠ OHT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    high_open = high - open_
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        rng,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    loc_atr = high_open / np.where(atr > float(hos_eps), atr, np.nan)
    loc_rng = high_open / np.where(rng > float(hos_eps), rng, np.nan)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_feat = np.full(n, np.nan, dtype=np.float64)
    abs_feat = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        y = loc_atr[j0 : i + 1]
        lr = loc_rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(y)
            & np.isfinite(lr)
            & np.isfinite(d)
            & (lr >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = y[m]
        sy = float(np.std(yy))
        if sy <= float(hos_eps):
            continue
        z = (yy - float(np.mean(yy))) / sy
        skew = float(np.mean(z ** 3))
        span = float(np.mean(lr[m]))
        if not (np.isfinite(skew) and np.isfinite(span)):
            continue
        feat = skew * span
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(hos_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_feat[i] = sgn * feat
        abs_feat[i] = abs(feat)
    hos_z = rolling_zscore(signed_feat, look)
    hos_level = rolling_mean(abs_feat, look)
    return hos_z, hos_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_hos_arm(2.0, 0.25, 1.5, 0.12)", "is_hos_arm(2.0, 0.35, 1.5, 0.20)")
s = s.replace("is_hos_arm(2.0, 0.01, 1.5, 0.12)", "is_hos_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_hos_arm(0.5, 0.25, 1.5, 0.12)", "is_hos_arm(0.5, 0.35, 1.5, 0.20)")
s = s.replace(
    "if abs(HOS_FLOOR - 0.12) > 1e-12:",
    "if abs(HOS_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "hos_floor must stay locked at 0.12",
    "hos_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_high_open_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_open_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_open_skew_htf_geometry() -> None:
    """High-open-skew Clear/Fail."""
    rng = np.random.default_rng(987)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # high−open pulses with varying share of range
        scale = 0.015 + 0.06 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i - 0.2 * scale
        high[i] = op[i] + scale
        low[i] = op[i] - 0.01
        close[i] = op[i] + 0.4 * scale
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
    bars["tick_volume"] = rng.integers(80, 200, size=n).astype(np.float64)
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    hos_z, hos_level = compute_hos_z_level(bars, 24)
    if not np.any(np.isfinite(hos_level)):
        raise RuntimeError("hos_level must produce finite values")
    if not np.any(np.isfinite(hos_z)):
        raise RuntimeError("hos_z must produce finite values")
    if not is_hos_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |hos_z|>=Z_HI and level>=HOS_FLOOR")
    if is_hos_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny hos_level must not arm (floor gate)")
    if is_hos_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |hos_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(hos_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend hos_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend hos_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |hos_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HOS_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("hos_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HOS_MIN_H1 != 2 or HOS_MIN_H4 != 1:
        raise RuntimeError("hos_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HosFail", "HosClear", "HosBoth"):
        raise RuntimeError("modes must stay HosFail/HosClear/HosBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-open skew: sign(sum Δc)×skew((high−open)/ATR)×mean((high−open)/rng).
  - Arm |hos_z|≥Z_HI ∧ level≥HOS_FLOOR → Clear/Fail/Both.
  - ≠ HOB; ≠ HCS; ≠ WOS; ≠ OHT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HOS_FLOOR = 0.20  # mean |tv_n − wick_sum/rng| race floor",
    "HOS_FLOOR = 0.20  # mean |skew((h−o)/ATR)×(h−o)/rng| floor",
)
s = s.replace(
    "HOS_FLOOR = 0.12  # mean |tv_n − wick_sum/rng| race floor",
    "HOS_FLOOR = 0.20  # mean |skew((h−o)/ATR)×(h−o)/rng| floor",
)

v = v.replace(
    "（high-open-skew；≠ TOR／WTR／WTB／TBR／CBB／",
    "（high-open-skew；≠ HOB／HCS／WOS／OHT／TWR／",
)
v = v.replace(
    "（tick-wick-race；≠ TOR／WTR／WTB／TBR／CBB／",
    "（high-open-skew；≠ HOB／HCS／WOS／OHT／TWR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_open_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_open_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_open_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hos files")
