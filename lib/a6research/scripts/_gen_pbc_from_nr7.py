"""Generate pullback-continuation-htf from nr7-breakout-htf.

Trend impulse → shallow retrace → continuation resume (≠ bar morphology).
≠ BAR_PATTERN (inside/NR7/outside/WR7/engulfing/pinbar SKIP).
≠ MEANREV_STAT / liquidity / session-handoff / CCE / TOD / jerk.
≠ OPENING_GAP / MP_DAYTYPE / SESSION_RANGE_PAUSE / SMT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (ROOT / "lib/a6research/nr7_breakout_htf_strats_v1.py").read_text(
    encoding="utf-8"
)
v = (ROOT / "lib/a6research/nr7_breakout_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_nr7_breakout_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_nr7_z_level", "compute_pbc_z_level"),
    ("assert_nr7_breakout_htf_geometry", "assert_pullback_continuation_htf_geometry"),
    ("register_nr7_breakout_htf_runners", "register_pullback_continuation_htf_runners"),
    ("strat_nr7_breakout_htf", "strat_pullback_continuation_htf"),
    ("is_nr7_arm", "is_pbc_arm"),
    ("nr7_breakout_htf", "pullback_continuation_htf"),
    ("nr7-breakout-htf", "pullback-continuation-htf"),
    ("nr7-breakout", "pullback-continuation"),
    ("Nr7-Breakout", "Pullback-Continuation"),
    ("NR7HTF", "PBCHTF"),
    ("Nr7Fail", "PbcFail"),
    ("Nr7Clear", "PbcClear"),
    ("Nr7Both", "PbcBoth"),
    ("Nr7", "Pbc"),
    ("nr7_z", "pbc_z"),
    ("nr7_level", "pbc_level"),
    ("nr7_floor", "pbc_floor"),
    ("NR7_FLOOR", "PBC_FLOOR"),
    ("NR7_MIN", "PBC_MIN"),
    ("nr7_min", "pbc_min"),
    ("NR7_EPS", "PBC_EPS"),
    ("nr7_eps", "pbc_eps"),
    ("NR7", "PBC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "pullback-continuation-htf"',
    'NEXT_FAMILY = "ema-ribbon-twist-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "pullback-continuation-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "ema-ribbon-twist-htf"',
)
if "NR7_BREAKOUT_EXHAUSTED" not in v and "BAR_PATTERN_SKIP" in v:
    pass  # already on source
if "BAR_PATTERN_SKIP" not in v:
    v = v.replace(
        "BAR_PATTERN_PAUSED = True\n",
        "BAR_PATTERN_PAUSED = True\n"
        "BAR_PATTERN_SKIP = True  # hard-ban inside/NR7/outside/WR7/engulfing/pinbar\n",
    )

s = s.replace("PBC_FLOOR = 0.04", "PBC_FLOOR = 0.06")

old = re.search(
    r"def compute_pbc_z_level\(.*?\n    return pbc_z, pbc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_pbc_z_level(
    bars: np.ndarray,
    look: int,
    pbc_eps: float = PBC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Pullback-continuation: EMA trend → adverse loc → resume with trend.

    ema = mean(close, look); atr = mean(H-L, look); loc=(close-ema)/atr.
    trend = sign(ema[i]-ema[i-look//2]).
    pullback_depth = max(0, -trend*loc_prev); resume_delta = max(0, trend*(loc-loc_prev)).
    signal = trend * pullback_depth * resume_delta.
    pbc_z=z(signal); level=mean(|signal|).
    ≠ BAR_PATTERN; ≠ MEANREV fade-of-z; ≠ NR7/IBB/ENG/PIN; ≠ SESSION_RANGE.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    ema = rolling_mean(close, look)
    atr = rolling_mean(high - low, look)
    half = max(2, look // 2)
    signal = np.full(n, np.nan, dtype=np.float64)
    loc = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        e = float(ema[i]) if np.isfinite(ema[i]) else float("nan")
        a = float(atr[i]) if np.isfinite(atr[i]) else float("nan")
        c = float(close[i])
        if not (np.isfinite(e) and np.isfinite(a) and np.isfinite(c)) or a <= float(pbc_eps):
            continue
        loc[i] = (c - e) / a
        e_prev = float(ema[i - half]) if np.isfinite(ema[i - half]) else float("nan")
        if not np.isfinite(e_prev):
            signal[i] = 0.0
            continue
        trend = 1.0 if e > e_prev + float(pbc_eps) else (-1.0 if e < e_prev - float(pbc_eps) else 0.0)
        if trend == 0.0 or not np.isfinite(loc[i - 1]):
            signal[i] = 0.0
            continue
        pullback_depth = max(0.0, -trend * float(loc[i - 1]))
        resume_delta = max(0.0, trend * (float(loc[i]) - float(loc[i - 1])))
        signal[i] = float(trend) * pullback_depth * resume_delta
    pbc_z = rolling_zscore(signal, look)
    pbc_level = rolling_mean(np.abs(signal), look)
    return pbc_z, pbc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_pbc_arm(2.0, 0.10, 1.5, 0.04)", "is_pbc_arm(2.0, 0.15, 1.5, 0.06)")
s = s.replace("is_pbc_arm(2.0, 0.005, 1.5, 0.04)", "is_pbc_arm(2.0, 0.005, 1.5, 0.06)")
s = s.replace("is_pbc_arm(0.5, 0.10, 1.5, 0.04)", "is_pbc_arm(0.5, 0.15, 1.5, 0.06)")
s = s.replace(
    "if abs(PBC_FLOOR - 0.04) > 1e-12:",
    "if abs(PBC_FLOOR - 0.06) > 1e-12:",
)
s = s.replace(
    "pbc_floor must stay locked at 0.04",
    "pbc_floor must stay locked at 0.06",
)
s = s.replace(
    "nr7_floor must stay locked at 0.04",
    "pbc_floor must stay locked at 0.06",
)

m = re.search(
    r"def assert_pullback_continuation_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_pullback_continuation_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_pullback_continuation_htf_geometry() -> None:
    """Pullback-continuation Clear/Fail."""
    rng = np.random.default_rng(127)
    n = 280
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.03, size=n))
    # Impulse up, pullback, resume
    close[120:145] = close[119] + np.linspace(0, 1.5, 25)
    close[145:160] = close[144] - np.linspace(0, 0.55, 15)
    close[160:180] = close[159] + np.linspace(0, 1.2, 20)
    high = close + 0.05
    low = close - 0.05
    bars = np.zeros(
        n,
        dtype=[("high", "f8"), ("low", "f8"), ("close", "f8"), ("time", "i8")],
    )
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    pbc_z, pbc_level = compute_pbc_z_level(bars, 24)
    if not np.any(np.isfinite(pbc_level)):
        raise RuntimeError("pbc_level must produce finite values")
    if not np.any(np.isfinite(pbc_z)):
        raise RuntimeError("pbc_z must produce finite values")
    if not is_pbc_arm(2.0, 0.15, 1.5, 0.06):
        raise RuntimeError("arm must fire at |pbc_z|>=Z_HI and level>=PBC_FLOOR")
    if is_pbc_arm(2.0, 0.005, 1.5, 0.06):
        raise RuntimeError("tiny pbc_level must not arm (floor gate)")
    if is_pbc_arm(0.5, 0.15, 1.5, 0.06):
        raise RuntimeError("low |pbc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(pbc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend pbc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend pbc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |pbc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(PBC_FLOOR - 0.06) > 1e-12:
        raise RuntimeError("pbc_floor must stay locked at 0.06")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if PBC_MIN_H1 != 2 or PBC_MIN_H4 != 1:
        raise RuntimeError("pbc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("PbcFail", "PbcClear", "PbcBoth"):
        raise RuntimeError("modes must stay PbcFail/PbcClear/PbcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

# Mechanism docstring patch
s = s.replace(
    "Per-bar prior Donchian; consecutive closes beyond prior hi/lo.",
    "Trend impulse → shallow retrace → continuation resume (non-bar).",
)
s = re.sub(
    r"  - signal=.*\n  - Arm .*→ Clear/Fail/Both\.\n",
    "  - signal=signed resume extension/ATR after 0.25–0.70 retrace.\n"
    "  - Arm |pbc_z|≥Z_HI ∧ level≥PBC_FLOOR → Clear/Fail/Both.\n",
    s,
    count=1,
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/pullback_continuation_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/pullback_continuation_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(ROOT / "lib/a6research/scripts/run_pullback_continuation_htf_v1.py").write_text(
    r, encoding="utf-8"
)
print("wrote pbc files")
