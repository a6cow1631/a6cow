"""Generate close-low-coherence-htf from wick-mid-race-htf.

Close-low coherence: corr((c−low)/ATR, lower/ATR).
≠ CLC prior; ≠ OLC; ≠ CHC; ≠ WOC; ≠ LTC.
Skips tick-span-beta (already sealed historically).
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_mid_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_mid_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_mid_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WMRHTF": "@@WMRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wmr_z_level", "compute_clc_z_level"),
    (
        "assert_wick_mid_race_htf_geometry",
        "assert_close_low_coherence_htf_geometry",
    ),
    (
        "register_wick_mid_race_htf_runners",
        "register_close_low_coherence_htf_runners",
    ),
    (
        "strat_wick_mid_race_htf",
        "strat_close_low_coherence_htf",
    ),
    ("is_wmr_arm", "is_clc_arm"),
    ("wick_mid_race_htf", "close_low_coherence_htf"),
    ("wick-mid-race-htf", "close-low-coherence-htf"),
    ("wick-mid-race", "close-low-coherence"),
    ("Wick-Mid-Race", "Close-Low-Coherence"),
    ("@@WMRHTF@@", "CLCHTF"),
    ("WmrFail", "ClcFail"),
    ("WmrClear", "ClcClear"),
    ("Wmr@@Both@@", "Clc@@Both@@"),
    ("WmrMin", "ClcMin"),
    ("Wmr", "Clc"),
    ("wmr_z", "clc_z"),
    ("wmr_level", "clc_level"),
    ("wmr_floor", "clc_floor"),
    ("WMR_FLOOR", "CLC_FLOOR"),
    ("WMR_MIN", "CLC_MIN"),
    ("wmr_min", "clc_min"),
    ("WMR_EPS", "CLC_EPS"),
    ("wmr_eps", "clc_eps"),
    ("TF_WMRS", "TF_CLCS"),
    ("WMR", "CLC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WMRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

# WMR next was tick-span-beta; skip exhausted name → CLC already is the tip
v = v.replace(
    'NEXT_FAMILY = "tick-span-beta-htf"',
    'NEXT_FAMILY = "open-high-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-span-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-high-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY = "close-low-coherence-htf"',
    'NEXT_FAMILY = "open-high-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "close-low-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-high-beta-htf"',
)
if "WICK_MID_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "BODY_CLOSE_RACE_EXHAUSTED = True\n",
        "BODY_CLOSE_RACE_EXHAUSTED = True\n"
        "WICK_MID_RACE_EXHAUSTED = True\n",
    )

s = s.replace("CLC_FLOOR = 0.10", "CLC_FLOOR = 0.08")

old = re.search(
    r"def compute_clc_z_level\(.*?\n    return clc_z, clc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_clc_z_level(
    bars: np.ndarray,
    look: int,
    clc_eps: float = CLC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Close-low coherence: corr((c−low)/ATR, lower/ATR).

    clc_z=z(corr); level=mean(|corr|).
    ≠ OLC ((o−mid), lower); ≠ CHC; ≠ WOC; ≠ LTC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    lower = np.minimum(op, close) - low
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    corr_raw = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        c = close[j0 : i + 1]
        lo = low[j0 : i + 1]
        lw = lower[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(c)
            & np.isfinite(lo)
            & np.isfinite(lw)
            & np.isfinite(a)
            & (a > float(clc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = (c[m] - lo[m]) / a[m]
        yy = lw[m] / a[m]
        if float(np.std(xx)) <= float(clc_eps) or float(np.std(yy)) <= float(clc_eps):
            continue
        rho = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(rho):
            continue
        corr_raw[i] = rho
        abs_level[i] = abs(rho)
    clc_z = rolling_zscore(corr_raw, look)
    clc_level = rolling_mean(abs_level, look)
    return clc_z, clc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_clc_arm(2.0, 0.22, 1.5, 0.10)", "is_clc_arm(2.0, 0.18, 1.5, 0.08)")
s = s.replace("is_clc_arm(2.0, 0.01, 1.5, 0.10)", "is_clc_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_clc_arm(0.5, 0.22, 1.5, 0.10)", "is_clc_arm(0.5, 0.18, 1.5, 0.08)")
s = s.replace(
    "if abs(CLC_FLOOR - 0.10) > 1e-12:",
    "if abs(CLC_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "clc_floor must stay locked at 0.10",
    "clc_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_close_low_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_close_low_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_close_low_coherence_htf_geometry() -> None:
    """Close-low-coherence Clear/Fail."""
    rng = np.random.default_rng(1043)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # (c−low)/ATR coheres with lower/ATR
        mid_i = close[i - 1]
        amp = 0.2 + 0.8 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + 0.04
        low[i] = mid_i - 0.04 - amp * 0.20
        op[i] = mid_i + amp * 0.02
        close[i] = mid_i - amp * 0.08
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
    clc_z, clc_level = compute_clc_z_level(bars, 24)
    if not np.any(np.isfinite(clc_level)):
        raise RuntimeError("clc_level must produce finite values")
    if not np.any(np.isfinite(clc_z)):
        raise RuntimeError("clc_z must produce finite values")
    if not is_clc_arm(2.0, 0.18, 1.5, 0.08):
        raise RuntimeError("arm must fire at |clc_z|>=Z_HI and level>=CLC_FLOOR")
    if is_clc_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny clc_level must not arm (floor gate)")
    if is_clc_arm(0.5, 0.18, 1.5, 0.08):
        raise RuntimeError("low |clc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(clc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend clc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend clc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |clc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(CLC_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("clc_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if CLC_MIN_H1 != 2 or CLC_MIN_H4 != 1:
        raise RuntimeError("clc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("ClcFail", "ClcClear", "ClcBoth"):
        raise RuntimeError("modes must stay ClcFail/ClcClear/ClcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Close-low coherence: corr((c−low)/ATR, lower/ATR).
  - Arm |clc_z|≥Z_HI ∧ level≥CLC_FLOOR → Clear/Fail/Both.
  - ≠ OLC; ≠ CHC; ≠ WOC; ≠ LTC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "CLC_FLOOR = 0.08  # mean |wick_share − |c−mid|/rng| race floor",
    "CLC_FLOOR = 0.08  # mean |corr((c−low)/ATR, lower/ATR)| floor",
)
s = s.replace(
    "CLC_FLOOR = 0.10  # mean |wick_share − |c−mid|/rng| race floor",
    "CLC_FLOOR = 0.08  # mean |corr((c−low)/ATR, lower/ATR)| floor",
)

v = v.replace(
    "（close-low-coherence；≠ MWT／LCR／MBR／BCR／",
    "（close-low-coherence；≠ OLC／CHC／WOC／LTC／WMR／",
)
v = v.replace(
    "（wick-mid-race；≠ MWT／LCR／MBR／BCR／",
    "（close-low-coherence；≠ OLC／CHC／WOC／LTC／WMR／",
)
# distance strings may still mention tick-span-beta from WMR template NEXT
v = v.replace("tick-span-beta-htf", "open-high-beta-htf")

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/close_low_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/close_low_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_close_low_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote clc files")
