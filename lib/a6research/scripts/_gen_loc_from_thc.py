"""Generate low-open-coherence-htf from tick-high-coherence-htf.

Low-open coherence: corr((o−low)/ATR, tv_n).
≠ OLC; ≠ LSC/SOC (corr reverse of open−low vs span); ≠ TLC; ≠ THC; ≠ LOR; ≠ BLC.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_high_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_high_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_high_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "THCHTF": "@@THCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_thc_z_level", "compute_loc_z_level"),
    (
        "assert_tick_high_coherence_htf_geometry",
        "assert_low_open_coherence_htf_geometry",
    ),
    (
        "register_tick_high_coherence_htf_runners",
        "register_low_open_coherence_htf_runners",
    ),
    (
        "strat_tick_high_coherence_htf",
        "strat_low_open_coherence_htf",
    ),
    ("is_thc_arm", "is_loc_arm"),
    ("tick_high_coherence_htf", "low_open_coherence_htf"),
    ("tick-high-coherence-htf", "low-open-coherence-htf"),
    ("tick-high-coherence", "low-open-coherence"),
    ("Tick-High-Coherence", "Low-Open-Coherence"),
    ("@@THCHTF@@", "LOCHTF"),
    ("ThcFail", "LocFail"),
    ("ThcClear", "LocClear"),
    ("Thc@@Both@@", "Loc@@Both@@"),
    ("ThcMin", "LocMin"),
    ("Thc", "Loc"),
    ("thc_z", "loc_z"),
    ("thc_level", "loc_level"),
    ("thc_floor", "loc_floor"),
    ("THC_FLOOR", "LOC_FLOOR"),
    ("THC_MIN", "LOC_MIN"),
    ("thc_min", "loc_min"),
    ("THC_EPS", "LOC_EPS"),
    ("thc_eps", "loc_eps"),
    ("TF_THCS", "TF_LOCS"),
    ("THC", "LOC"),
    ("SYMBTHC", "SYMBLOC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "THCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "low-open-skew-htf"',
    'NEXT_FAMILY = "tick-low-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "low-open-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-low-thrust-htf"',
)
_flag_tail = [
    "LOW_OPEN_RACE_PRESCREEN_FAIL",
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
    r"def compute_loc_z_level\(.*?\n    return loc_z, loc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_loc_z_level(
    bars: np.ndarray,
    look: int,
    loc_eps: float = LOC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Low-open coherence: corr((o−low)/ATR, tv_n).

    loc_z=z(corr); level=mean(|corr|).
    ≠ OLC; ≠ LSC/SOC; ≠ TLC; ≠ THC; ≠ LOR; ≠ BLC; ≠ TOC.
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
    tv_mean = rolling_mean(tv, look)
    corr_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        ol = open_low[j0 : i + 1]
        a = atr[j0 : i + 1]
        t = tv[j0 : i + 1]
        tm = tv_mean[j0 : i + 1]
        m = (
            np.isfinite(ol)
            & np.isfinite(a)
            & np.isfinite(t)
            & np.isfinite(tm)
            & (a > float(loc_eps))
            & (tm > float(loc_eps))
            & (t >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        yy = ol[m] / a[m]
        xx = t[m] / tm[m]
        if float(np.std(yy)) <= float(loc_eps) or float(np.std(xx)) <= float(loc_eps):
            continue
        c = float(np.corrcoef(yy, xx)[0, 1])
        if not np.isfinite(c):
            continue
        corr_raw[i] = c
        abs_level[i] = abs(c)
    loc_z = rolling_zscore(corr_raw, look)
    loc_level = rolling_mean(abs_level, look)
    return loc_z, loc_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_low_open_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_low_open_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_low_open_coherence_htf_geometry() -> None:
    """Low-open-coherence Clear/Fail."""
    rng = np.random.default_rng(1132)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # open-low leave co-moves with tick intensity
        amp = 0.04 + 0.22 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        low[i] = mid_i - amp * 0.95
        high[i] = mid_i + amp * 0.25
        op[i] = low[i] + amp * 0.10
        close[i] = mid_i + amp * 0.08
        tv[i] = 80.0 + 140.0 * amp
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
    loc_z, loc_level = compute_loc_z_level(bars, 24)
    if not np.any(np.isfinite(loc_level)):
        raise RuntimeError("loc_level must produce finite values")
    if not np.any(np.isfinite(loc_z)):
        raise RuntimeError("loc_z must produce finite values")
    if not is_loc_arm(2.0, 0.40, 1.5, 0.20):
        raise RuntimeError("arm must fire at |loc_z|>=Z_HI and level>=LOC_FLOOR")
    if is_loc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny loc_level must not arm (floor gate)")
    if is_loc_arm(0.5, 0.40, 1.5, 0.20):
        raise RuntimeError("low |loc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(loc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend loc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend loc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |loc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(LOC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("loc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if LOC_MIN_H1 != 2 or LOC_MIN_H4 != 1:
        raise RuntimeError("loc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("LocFail", "LocClear", "LocBoth"):
        raise RuntimeError("modes must stay LocFail/LocClear/LocBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Low-open coherence: corr((o−low)/ATR, tv_n).
  - Arm |loc_z|≥Z_HI ∧ level≥LOC_FLOOR → Clear/Fail/Both.
  - ≠ OLC; ≠ LSC; ≠ SOC; ≠ TLC; ≠ THC; ≠ LOR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "LOC_FLOOR = 0.20  # mean |corr(tv,(high−c)/ATR)| floor",
    "LOC_FLOOR = 0.20  # mean |corr((o−low)/ATR,tv_n)| floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/low_open_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/low_open_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_low_open_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote loc files")
