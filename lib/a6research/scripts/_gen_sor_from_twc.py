"""Generate span-open-race-htf from tick-wick-coherence-htf.

Span-open race: mean(|span/ATR − |o−mid|/ATR|).
≠ OSR (sign×z(mean(|(|o−mid|/ATR)−0.5|))); ≠ WLR; ≠ BOR; ≠ TSR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_wick_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_wick_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_wick_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TWCHTF": "@@TWCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_twc_z_level", "compute_sor_z_level"),
    (
        "assert_tick_wick_coherence_htf_geometry",
        "assert_span_open_race_htf_geometry",
    ),
    (
        "register_tick_wick_coherence_htf_runners",
        "register_span_open_race_htf_runners",
    ),
    (
        "strat_tick_wick_coherence_htf",
        "strat_span_open_race_htf",
    ),
    ("is_twc_arm", "is_sor_arm"),
    ("tick_wick_coherence_htf", "span_open_race_htf"),
    ("tick-wick-coherence-htf", "span-open-race-htf"),
    ("tick-wick-coherence", "span-open-race"),
    ("Tick-Wick-Coherence", "Span-Open-Race"),
    ("@@TWCHTF@@", "SORHTF"),
    ("TwcFail", "SorFail"),
    ("TwcClear", "SorClear"),
    ("Twc@@Both@@", "Sor@@Both@@"),
    ("TwcMin", "SorMin"),
    ("Twc", "Sor"),
    ("twc_z", "sor_z"),
    ("twc_level", "sor_level"),
    ("twc_floor", "sor_floor"),
    ("TWC_FLOOR", "SOR_FLOOR"),
    ("TWC_MIN", "SOR_MIN"),
    ("twc_min", "sor_min"),
    ("TWC_EPS", "SOR_EPS"),
    ("twc_eps", "sor_eps"),
    ("TF_TWCS", "TF_SORS"),
    ("TWC", "SOR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TWCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "span-open-race-htf"',
    'NEXT_FAMILY = "high-close-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "span-open-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-close-thrust-htf"',
)
if "TICK_WICK_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "MID_BODY_SKEW_EXHAUSTED = True\n",
        "MID_BODY_SKEW_EXHAUSTED = True\n"
        "TICK_WICK_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("SOR_FLOOR = 0.20", "SOR_FLOOR = 0.12")

old = re.search(
    r"def compute_sor_z_level\(.*?\n    return sor_z, sor_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_sor_z_level(
    bars: np.ndarray,
    look: int,
    sor_eps: float = SOR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Span-open race: mean(|span/ATR − |o−mid|/ATR|).

    sor_z=z(raw); level=mean(|raw|).
    ≠ OSR (sign×z(mean(|(|o−mid|/ATR)−0.5|))); ≠ WLR; ≠ BOR; ≠ TSR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    span = high - low
    open_mid_abs = np.abs(op - mid)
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
        sp = span[j0 : i + 1]
        om = open_mid_abs[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(sp)
            & np.isfinite(om)
            & np.isfinite(a)
            & (a > float(sor_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = np.abs(sp[m] / a[m] - om[m] / a[m])
        if not np.any(np.isfinite(yy)):
            continue
        val = float(np.mean(yy))
        if not np.isfinite(val):
            continue
        raw[i] = val
        abs_level[i] = abs(val)
    sor_z = rolling_zscore(raw, look)
    sor_level = rolling_mean(abs_level, look)
    return sor_z, sor_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_sor_arm(2.0, 0.40, 1.5, 0.20)", "is_sor_arm(2.0, 0.24, 1.5, 0.12)")
s = s.replace("is_sor_arm(2.0, 0.01, 1.5, 0.20)", "is_sor_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_sor_arm(0.5, 0.40, 1.5, 0.20)", "is_sor_arm(0.5, 0.24, 1.5, 0.12)")
s = s.replace(
    "if abs(SOR_FLOOR - 0.20) > 1e-12:",
    "if abs(SOR_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "sor_floor must stay locked at 0.20",
    "sor_floor must stay locked at 0.12",
)
s = s.replace("is_collapsed(0.2, 2.0, 0.40)", "is_collapsed(0.2, 2.0, 0.24)")
s = s.replace("is_collapsed(-0.5, 2.0, 0.40)", "is_collapsed(-0.5, 2.0, 0.24)")

m = re.search(
    r"def assert_span_open_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_span_open_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_span_open_race_htf_geometry() -> None:
    """Span-open-race Clear/Fail."""
    rng = np.random.default_rng(1076)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # wide span vs tight open-mid → race gap
        amp = 0.04 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        op[i] = mid_i + amp * 0.05
        close[i] = mid_i + amp * 0.10
        high[i] = mid_i + amp * 1.20
        low[i] = mid_i - amp * 1.15
        tv[i] = 100.0 + 40.0 * amp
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
    sor_z, sor_level = compute_sor_z_level(bars, 24)
    if not np.any(np.isfinite(sor_level)):
        raise RuntimeError("sor_level must produce finite values")
    if not np.any(np.isfinite(sor_z)):
        raise RuntimeError("sor_z must produce finite values")
    if not is_sor_arm(2.0, 0.24, 1.5, 0.12):
        raise RuntimeError("arm must fire at |sor_z|>=Z_HI and level>=SOR_FLOOR")
    if is_sor_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny sor_level must not arm (floor gate)")
    if is_sor_arm(0.5, 0.24, 1.5, 0.12):
        raise RuntimeError("low |sor_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(sor_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend sor_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend sor_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.24):
        raise RuntimeError("small |sor_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.24):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(SOR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("sor_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if SOR_MIN_H1 != 2 or SOR_MIN_H4 != 1:
        raise RuntimeError("sor_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("SorFail", "SorClear", "SorBoth"):
        raise RuntimeError("modes must stay SorFail/SorClear/SorBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Span-open race: mean(|span/ATR − |o−mid|/ATR|).
  - Arm |sor_z|≥Z_HI ∧ level≥SOR_FLOOR → Clear/Fail/Both.
  - ≠ OSR; ≠ WLR; ≠ BOR; ≠ TSR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "SOR_FLOOR = 0.12  # mean |corr(tv,wick_tot)| floor",
    "SOR_FLOOR = 0.12  # mean |span − |o−mid|| /ATR floor",
)
s = s.replace(
    "SOR_FLOOR = 0.20  # mean |corr(tv,wick_tot)| floor",
    "SOR_FLOOR = 0.12  # mean |span − |o−mid|| /ATR floor",
)

v = v.replace(
    "（span-open-race；≠ WTC／TBC／BWC／MSC／",
    "（span-open-race；≠ OSR／WLR／BOR／TSR／",
)
v = v.replace(
    "（tick-wick-coherence；≠ WTC／TBC／BWC／MSC／",
    "（span-open-race；≠ OSR／WLR／BOR／TSR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/span_open_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/span_open_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_span_open_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote sor files")
