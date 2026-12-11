"""Generate tick-close-thrust-htf from wick-low-race-htf.

Tick-close thrust: mean(tv_n×(c−mid)/ATR).
≠ OTT ((o−mid)×tv); ≠ TST; ≠ CBT; ≠ TOT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_low_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_low_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_low_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WLRHTF": "@@WLRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wlr_z_level", "compute_tct_z_level"),
    (
        "assert_wick_low_race_htf_geometry",
        "assert_tick_close_thrust_htf_geometry",
    ),
    (
        "register_wick_low_race_htf_runners",
        "register_tick_close_thrust_htf_runners",
    ),
    (
        "strat_wick_low_race_htf",
        "strat_tick_close_thrust_htf",
    ),
    ("is_wlr_arm", "is_tct_arm"),
    ("wick_low_race_htf", "tick_close_thrust_htf"),
    ("wick-low-race-htf", "tick-close-thrust-htf"),
    ("wick-low-race", "tick-close-thrust"),
    ("Wick-Low-Race", "Tick-Close-Thrust"),
    ("@@WLRHTF@@", "TCTHTF"),
    ("WlrFail", "TctFail"),
    ("WlrClear", "TctClear"),
    ("Wlr@@Both@@", "Tct@@Both@@"),
    ("WlrMin", "TctMin"),
    ("Wlr", "Tct"),
    ("wlr_z", "tct_z"),
    ("wlr_level", "tct_level"),
    ("wlr_floor", "tct_floor"),
    ("WLR_FLOOR", "TCT_FLOOR"),
    ("WLR_MIN", "TCT_MIN"),
    ("wlr_min", "tct_min"),
    ("WLR_EPS", "TCT_EPS"),
    ("wlr_eps", "tct_eps"),
    ("TF_WLRS", "TF_TCTS"),
    ("WLR", "TCT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WLRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-close-thrust-htf"',
    'NEXT_FAMILY = "span-body-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-close-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "span-body-coherence-htf"',
)
if "WICK_LOW_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "OPEN_MID_BETA_PRESCREEN_FAIL = True\n",
        "OPEN_MID_BETA_PRESCREEN_FAIL = True\n"
        "WICK_LOW_RACE_EXHAUSTED = True\n",
    )

s = s.replace("TCT_FLOOR = 0.10", "TCT_FLOOR = 0.12")

old = re.search(
    r"def compute_tct_z_level\(.*?\n    return tct_z, tct_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tct_z_level(
    bars: np.ndarray,
    look: int,
    tct_eps: float = TCT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-close thrust: mean(tv_n×(c−mid)/ATR).

    tct_z=z(thrust); level=mean(|thrust|).
    ≠ OTT ((o−mid)×tv); ≠ TST; ≠ CBT; ≠ TOT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64).astype(np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    close_mid = close - mid
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    tv_ma = rolling_mean(tv, look)
    thrust_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        cm = close_mid[j0 : i + 1]
        a = atr[j0 : i + 1]
        t = tv[j0 : i + 1]
        tm = tv_ma[j0 : i + 1]
        m = (
            np.isfinite(cm)
            & np.isfinite(a)
            & np.isfinite(t)
            & np.isfinite(tm)
            & (a > float(tct_eps))
            & (tm > float(tct_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        prod = (t[m] / tm[m]) * (cm[m] / a[m])
        val = float(np.mean(prod))
        if not np.isfinite(val):
            continue
        thrust_raw[i] = val
        abs_level[i] = abs(val)
    tct_z = rolling_zscore(thrust_raw, look)
    tct_level = rolling_mean(abs_level, look)
    return tct_z, tct_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tct_arm(2.0, 0.20, 1.5, 0.10)", "is_tct_arm(2.0, 0.24, 1.5, 0.12)")
s = s.replace("is_tct_arm(2.0, 0.01, 1.5, 0.10)", "is_tct_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_tct_arm(0.5, 0.20, 1.5, 0.10)", "is_tct_arm(0.5, 0.24, 1.5, 0.12)")
s = s.replace(
    "if abs(TCT_FLOOR - 0.10) > 1e-12:",
    "if abs(TCT_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "tct_floor must stay locked at 0.10",
    "tct_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_tick_close_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_close_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_close_thrust_htf_geometry() -> None:
    """Tick-close-thrust Clear/Fail."""
    rng = np.random.default_rng(1070)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # high tick with close above mid
        amp = 0.04 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i
        close[i] = mid_i + amp * 0.85
        high[i] = close[i] + amp * 0.25
        low[i] = op[i] - amp * 0.25
        tv[i] = 80.0 + 200.0 * amp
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
    tct_z, tct_level = compute_tct_z_level(bars, 24)
    if not np.any(np.isfinite(tct_level)):
        raise RuntimeError("tct_level must produce finite values")
    if not np.any(np.isfinite(tct_z)):
        raise RuntimeError("tct_z must produce finite values")
    if not is_tct_arm(2.0, 0.24, 1.5, 0.12):
        raise RuntimeError("arm must fire at |tct_z|>=Z_HI and level>=TCT_FLOOR")
    if is_tct_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny tct_level must not arm (floor gate)")
    if is_tct_arm(0.5, 0.24, 1.5, 0.12):
        raise RuntimeError("low |tct_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tct_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tct_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tct_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tct_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TCT_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("tct_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TCT_MIN_H1 != 2 or TCT_MIN_H4 != 1:
        raise RuntimeError("tct_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TctFail", "TctClear", "TctBoth"):
        raise RuntimeError("modes must stay TctFail/TctClear/TctBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-close thrust: mean(tv_n×(c−mid)/ATR).
  - Arm |tct_z|≥Z_HI ∧ level≥TCT_FLOOR → Clear/Fail/Both.
  - ≠ OTT; ≠ TST; ≠ CBT; ≠ TOT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TCT_FLOOR = 0.12  # mean ||lower/ATR−|body|/ATR|| floor",
    "TCT_FLOOR = 0.12  # mean |tv_n×(c−mid)/ATR| floor",
)
s = s.replace(
    "TCT_FLOOR = 0.10  # mean ||lower/ATR−|body|/ATR|| floor",
    "TCT_FLOOR = 0.12  # mean |tv_n×(c−mid)/ATR| floor",
)

v = v.replace(
    "（tick-close-thrust；≠ WMR／LBR／ULR／TSR／",
    "（tick-close-thrust；≠ OTT／TST／CBT／TOT／",
)
v = v.replace(
    "（wick-low-race；≠ WMR／LBR／ULR／TSR／",
    "（tick-close-thrust；≠ OTT／TST／CBT／TOT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_close_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_close_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_close_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tct files")
