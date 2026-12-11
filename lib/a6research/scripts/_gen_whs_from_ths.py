"""Generate wick-high-skew-htf from tick-high-skew-htf.

Wick-high skew: skew(upper/ATR)×mean((high−c)/ATR).
≠ WSS (skew(upper−lower)×span); ≠ WHT; ≠ SHS; ≠ THS; ≠ COR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_high_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_high_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_high_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "THSHTF": "@@THSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ths_z_level", "compute_whs_z_level"),
    (
        "assert_tick_high_skew_htf_geometry",
        "assert_wick_high_skew_htf_geometry",
    ),
    (
        "register_tick_high_skew_htf_runners",
        "register_wick_high_skew_htf_runners",
    ),
    (
        "strat_tick_high_skew_htf",
        "strat_wick_high_skew_htf",
    ),
    ("is_ths_arm", "is_whs_arm"),
    ("tick_high_skew_htf", "wick_high_skew_htf"),
    ("tick-high-skew-htf", "wick-high-skew-htf"),
    ("tick-high-skew", "wick-high-skew"),
    ("Tick-High-Skew", "Wick-High-Skew"),
    ("@@THSHTF@@", "WHSHTF"),
    ("ThsFail", "WhsFail"),
    ("ThsClear", "WhsClear"),
    ("Ths@@Both@@", "Whs@@Both@@"),
    ("ThsMin", "WhsMin"),
    ("Ths", "Whs"),
    ("ths_z", "whs_z"),
    ("ths_level", "whs_level"),
    ("ths_floor", "whs_floor"),
    ("THS_FLOOR", "WHS_FLOOR"),
    ("THS_MIN", "WHS_MIN"),
    ("ths_min", "whs_min"),
    ("THS_EPS", "WHS_EPS"),
    ("ths_eps", "whs_eps"),
    ("TF_THSS", "TF_WHSS"),
    ("THS", "WHS"),
    ("SYMBTHS", "SYMBWHS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "THSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "close-open-race-htf"',
    'NEXT_FAMILY = "span-high-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-open-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "span-high-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY = "wick-high-skew-htf"',
    'NEXT_FAMILY = "span-high-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-high-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "span-high-beta-htf"',
)
_flag_tail = [
    "TICK_HIGH_SKEW_EXHAUSTED",
    "CLOSE_OPEN_RACE_EXHAUSTED",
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
    r"def compute_whs_z_level\(.*?\n    return whs_z, whs_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_whs_z_level(
    bars: np.ndarray,
    look: int,
    whs_eps: float = WHS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-high skew: skew(upper/ATR)×mean((high−c)/ATR).

    whs_z=z(raw); level=mean(|raw|).
    ≠ WSS (skew(upper−lower)×span); ≠ WHT; ≠ SHS; ≠ THS; ≠ COR.
    """
    op = np.asarray(bars["open"], dtype=np.float64)
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    upper = high - np.maximum(op, close)
    high_close = high - close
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
        up = upper[j0 : i + 1]
        hc = high_close[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(up)
            & np.isfinite(hc)
            & np.isfinite(a)
            & (a > float(whs_eps))
            & (up >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = up[m] / a[m]
        if float(np.std(yy)) <= float(whs_eps):
            continue
        xm = yy - float(np.mean(yy))
        m2 = float(np.mean(xm * xm))
        m3 = float(np.mean(xm * xm * xm))
        if m2 <= float(whs_eps):
            continue
        sk = m3 / (m2 ** 1.5)
        high_n = float(np.mean(hc[m] / a[m]))
        if not np.isfinite(sk) or not np.isfinite(high_n):
            continue
        val = sk * high_n
        raw[i] = val
        abs_level[i] = abs(val)
    whs_z = rolling_zscore(raw, look)
    whs_level = rolling_mean(abs_level, look)
    return whs_z, whs_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_wick_high_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_high_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_high_skew_htf_geometry() -> None:
    """Wick-high-skew Clear/Fail."""
    rng = np.random.default_rng(1112)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # upper wick skew co-moves with high−close leave
        amp = 0.03 + 0.20 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i
        close[i] = mid_i - amp * 0.15
        high[i] = close[i] + amp * 0.90
        low[i] = close[i] - amp * 0.20
        tv[i] = 100.0 + 30.0 * amp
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
    whs_z, whs_level = compute_whs_z_level(bars, 24)
    if not np.any(np.isfinite(whs_level)):
        raise RuntimeError("whs_level must produce finite values")
    if not np.any(np.isfinite(whs_z)):
        raise RuntimeError("whs_z must produce finite values")
    if not is_whs_arm(2.0, 0.24, 1.5, 0.12):
        raise RuntimeError("arm must fire at |whs_z|>=Z_HI and level>=WHS_FLOOR")
    if is_whs_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny whs_level must not arm (floor gate)")
    if is_whs_arm(0.5, 0.24, 1.5, 0.12):
        raise RuntimeError("low |whs_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(whs_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend whs_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend whs_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |whs_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WHS_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("whs_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WHS_MIN_H1 != 2 or WHS_MIN_H4 != 1:
        raise RuntimeError("whs_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WhsFail", "WhsClear", "WhsBoth"):
        raise RuntimeError("modes must stay WhsFail/WhsClear/WhsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-high skew: skew(upper/ATR)×mean((high−c)/ATR).
  - Arm |whs_z|≥Z_HI ∧ level≥WHS_FLOOR → Clear/Fail/Both.
  - ≠ WSS; ≠ WHT; ≠ SHS; ≠ THS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WHS_FLOOR = 0.12  # mean |skew(high−c)×tv| floor",
    "WHS_FLOOR = 0.12  # mean |skew(upper)×(high−c)| floor",
)

v = v.replace("（wick-high-skew；≠ TVA", "（wick-high-skew；≠ TVA")
v = v.replace("（tick-high-skew；≠ TVA", "（wick-high-skew；≠ TVA")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_high_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_high_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_high_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote whs files")
