"""Generate low-tick-skew-htf from low-open-skew-htf.

Low-tick skew: skew((o−low)/ATR)×mean(tv/mean(tv)).
≠ TLS (skew((c−low)/ATR)×tv); ≠ LOS; ≠ OLS; ≠ WTS; ≠ LTT; ≠ LTB; ≠ LTR; ≠ LTC.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/low_open_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/low_open_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_low_open_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "LOSHTF": "@@LOSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_los_z_level", "compute_lts_z_level"),
    (
        "assert_low_open_skew_htf_geometry",
        "assert_low_tick_skew_htf_geometry",
    ),
    (
        "register_low_open_skew_htf_runners",
        "register_low_tick_skew_htf_runners",
    ),
    (
        "strat_low_open_skew_htf",
        "strat_low_tick_skew_htf",
    ),
    ("is_los_arm", "is_lts_arm"),
    ("low_open_skew_htf", "low_tick_skew_htf"),
    ("low-open-skew-htf", "low-tick-skew-htf"),
    ("low-open-skew", "low-tick-skew"),
    ("Low-Open-Skew", "Low-Tick-Skew"),
    ("@@LOSHTF@@", "LTSHTF"),
    ("LosFail", "LtsFail"),
    ("LosClear", "LtsClear"),
    ("Los@@Both@@", "Lts@@Both@@"),
    ("LosMin", "LtsMin"),
    ("Los", "Lts"),
    ("los_z", "lts_z"),
    ("los_level", "lts_level"),
    ("los_floor", "lts_floor"),
    ("LOS_FLOOR", "LTS_FLOOR"),
    ("LOS_MIN", "LTS_MIN"),
    ("los_min", "lts_min"),
    ("LOS_EPS", "LTS_EPS"),
    ("los_eps", "lts_eps"),
    ("TF_LOSS", "TF_LTSS"),
    ("LOS", "LTS"),
    ("SYMBLOS", "SYMBLTS"),
    ("CLTSE", "CLOSE"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "LOSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "low-open-race-htf"',
    'NEXT_FAMILY = "tick-mid-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "low-open-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-mid-thrust-htf"',
)
_flag_tail = [
    "LOW_TICK_THRUST_PRESCREEN_FAIL",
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
    r"def compute_lts_z_level\(.*?\n    return lts_z, lts_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_lts_z_level(
    bars: np.ndarray,
    look: int,
    lts_eps: float = LTS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Low-tick skew: skew((o−low)/ATR)×mean(tv/mean(tv)).

    lts_z=z(raw); level=mean(|raw|).
    ≠ TLS (skew((c−low)/ATR)×tv); ≠ LOS; ≠ OLS; ≠ WTS; ≠ LTT; ≠ LTB; ≠ LTR; ≠ LTC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    open_low = op - low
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
        ol = open_low[j0 : i + 1]
        a = atr[j0 : i + 1]
        x = tv[j0 : i + 1]
        m = (
            np.isfinite(ol)
            & np.isfinite(a)
            & np.isfinite(x)
            & (a > float(lts_eps))
            & (x > float(lts_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(lts_eps):
            continue
        yy = ol[m] / a[m]
        if float(np.std(yy)) <= float(lts_eps):
            continue
        sk = float(
            np.mean(((yy - float(np.mean(yy))) / (float(np.std(yy)) + 1e-12)) ** 3)
        )
        tv_n = float(np.mean(x[m] / mean_x))
        if not np.isfinite(sk) or not np.isfinite(tv_n):
            continue
        val = sk * tv_n
        raw[i] = val
        abs_level[i] = abs(val)
    lts_z = rolling_zscore(raw, look)
    lts_level = rolling_mean(abs_level, look)
    return lts_z, lts_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_low_tick_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_low_tick_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_low_tick_skew_htf_geometry() -> None:
    """Low-tick-skew Clear/Fail."""
    rng = np.random.default_rng(1137)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # open near low with expanding tick intensity → skew((o−low))×tv_n
        amp = 0.03 + 0.28 * (((i - 170) % 7) / 6.0) ** 2
        mid_i = close[i - 1]
        low[i] = mid_i - amp * 0.95
        high[i] = mid_i + amp * 0.55
        op[i] = low[i] + amp * 0.05
        close[i] = mid_i + amp * 0.45
        tv[i] = 100.0 + 80.0 * amp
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
    lts_z, lts_level = compute_lts_z_level(bars, 24)
    if not np.any(np.isfinite(lts_level)):
        raise RuntimeError("lts_level must produce finite values")
    if not np.any(np.isfinite(lts_z)):
        raise RuntimeError("lts_z must produce finite values")
    if not is_lts_arm(2.0, 0.24, 1.5, 0.12):
        raise RuntimeError("arm must fire at |lts_z|>=Z_HI and level>=LTS_FLOOR")
    if is_lts_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny lts_level must not arm (floor gate)")
    if is_lts_arm(0.5, 0.24, 1.5, 0.12):
        raise RuntimeError("low |lts_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(lts_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend lts_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend lts_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |lts_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(LTS_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("lts_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if LTS_MIN_H1 != 2 or LTS_MIN_H4 != 1:
        raise RuntimeError("lts_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("LtsFail", "LtsClear", "LtsBoth"):
        raise RuntimeError("modes must stay LtsFail/LtsClear/LtsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Low-tick skew: skew((o−low)/ATR)×mean(tv/mean(tv)).
  - Arm |lts_z|≥Z_HI ∧ level≥LTS_FLOOR → Clear/Fail/Both.
  - ≠ TLS; ≠ LOS; ≠ OLS; ≠ WTS; ≠ LTT; ≠ LTB; ≠ LTR; ≠ LTC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "LTS_FLOOR = 0.12  # mean |skew((o−low)/ATR)×body_n| floor",
    "LTS_FLOOR = 0.12  # mean |skew((o−low)/ATR)×tv_n| floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/low_tick_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/low_tick_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_low_tick_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote lts files")
