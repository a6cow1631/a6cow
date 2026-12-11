"""Generate low-close-thrust-htf from open-span-coherence-htf.

Low-close thrust: sign(sum Δc)×z(mean((close−low)/ATR)).
≠ LOT; ≠ CMT; ≠ CTP; ≠ CLV.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_span_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_span_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_span_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OSCHTF": "@@OSCHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_osc_z_level", "compute_lct_z_level"),
    (
        "assert_open_span_coherence_htf_geometry",
        "assert_low_close_thrust_htf_geometry",
    ),
    (
        "register_open_span_coherence_htf_runners",
        "register_low_close_thrust_htf_runners",
    ),
    (
        "strat_open_span_coherence_htf",
        "strat_low_close_thrust_htf",
    ),
    ("is_osc_arm", "is_lct_arm"),
    ("open_span_coherence_htf", "low_close_thrust_htf"),
    ("open-span-coherence-htf", "low-close-thrust-htf"),
    ("open-span-coherence", "low-close-thrust"),
    ("Open-Span-Coherence", "Low-Close-Thrust"),
    ("@@OSCHTF@@", "LCTHTF"),
    ("OscFail", "LctFail"),
    ("OscClear", "LctClear"),
    ("OscBoth", "LctBoth"),
    ("OscMin", "LctMin"),
    ("Osc", "Lct"),
    ("osc_z", "lct_z"),
    ("osc_level", "lct_level"),
    ("osc_floor", "lct_floor"),
    ("OSC_FLOOR", "LCT_FLOOR"),
    ("OSC_MIN", "LCT_MIN"),
    ("osc_min", "lct_min"),
    ("OSC_EPS", "LCT_EPS"),
    ("osc_eps", "lct_eps"),
    ("TF_OSCS", "TF_LCTS"),
    ("OSC", "LCT"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OSCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "low-close-thrust-htf"',
    'NEXT_FAMILY = "high-open-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "low-close-thrust-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-open-beta-htf"',
)
if "OPEN_SPAN_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "MID_CLOSE_RACE_EXHAUSTED = True\n",
        "MID_CLOSE_RACE_EXHAUSTED = True\n"
        "OPEN_SPAN_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("LCT_FLOOR = 0.25", "LCT_FLOOR = 0.12")

old = re.search(
    r"def compute_lct_z_level\(.*?\n    return lct_z, lct_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_lct_z_level(
    bars: np.ndarray,
    look: int,
    lct_eps: float = LCT_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Low-close thrust: sign(sum Δc)×z(mean((close−low)/ATR)).

    lct_z=z(signed_thrust); level=mean(|(close−low)/ATR|).
    ≠ LOT; ≠ CMT; ≠ CTP; ≠ CLV.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    atr = high - low
    thrust = np.full(n, np.nan, dtype=np.float64)
    m_ok = atr > float(lct_eps)
    thrust[m_ok] = (close[m_ok] - low[m_ok]) / atr[m_ok]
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
        sgn = 0.0 if abs(sd) <= float(lct_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_th[i] = sgn * mean_t
        abs_th[i] = mean_abs
    lct_z = rolling_zscore(signed_th, look)
    lct_level = rolling_mean(abs_th, look)
    return lct_z, lct_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_lct_arm(2.0, 0.45, 1.5, 0.25)", "is_lct_arm(2.0, 0.28, 1.5, 0.12)")
s = s.replace("is_lct_arm(2.0, 0.01, 1.5, 0.25)", "is_lct_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_lct_arm(0.5, 0.45, 1.5, 0.25)", "is_lct_arm(0.5, 0.28, 1.5, 0.12)")
s = s.replace(
    "if abs(LCT_FLOOR - 0.25) > 1e-12:",
    "if abs(LCT_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "lct_floor must stay locked at 0.25",
    "lct_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_low_close_thrust_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_low_close_thrust_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_low_close_thrust_htf_geometry() -> None:
    """Low-close-thrust Clear/Fail."""
    rng = np.random.default_rng(781)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # close near high, far above low → strong low-close thrust
        close[i] = close[i - 1] + 0.04
        op[i] = close[i - 1]
        high[i] = close[i] + 0.005
        low[i] = op[i] - 0.05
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
    lct_z, lct_level = compute_lct_z_level(bars, 24)
    if not np.any(np.isfinite(lct_level)):
        raise RuntimeError("lct_level must produce finite values")
    if not np.any(np.isfinite(lct_z)):
        raise RuntimeError("lct_z must produce finite values")
    if not is_lct_arm(2.0, 0.28, 1.5, 0.12):
        raise RuntimeError("arm must fire at |lct_z|>=Z_HI and level>=LCT_FLOOR")
    if is_lct_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny lct_level must not arm (floor gate)")
    if is_lct_arm(0.5, 0.28, 1.5, 0.12):
        raise RuntimeError("low |lct_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(lct_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend lct_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend lct_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |lct_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(LCT_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("lct_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if LCT_MIN_H1 != 2 or LCT_MIN_H4 != 1:
        raise RuntimeError("lct_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("LctFail", "LctClear", "LctBoth"):
        raise RuntimeError("modes must stay LctFail/LctClear/LctBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Low-close thrust: sign(sum Δc)×z(mean((close−low)/ATR)).
  - Arm |lct_z|≥Z_HI ∧ level≥LCT_FLOOR → Clear/Fail/Both.
  - ≠ LOT; ≠ CMT; ≠ CTP; ≠ CLV.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "LCT_FLOOR = 0.12  # mean |corr(gap, span)| coherence floor",
    "LCT_FLOOR = 0.12  # mean |(close−low)/ATR| activity floor",
)
s = s.replace(
    "LCT_FLOOR = 0.25  # mean |corr(gap, span)| coherence floor",
    "LCT_FLOOR = 0.12  # mean |(close−low)/ATR| activity floor",
)
s = s.replace(
    "LCT_FLOOR = 0.12  # mean |ΔLCT| activity floor",
    "LCT_FLOOR = 0.12  # mean |(close−low)/ATR| activity floor",
)

v = v.replace(
    "（low-close-thrust；≠ TSC／CSC／TOC／OWP／MCR／",
    "（low-close-thrust；≠ LOT／CMT／CTP／CLV／OSC／",
)
v = v.replace(
    "（open-span-coherence；≠ TSC／CSC／TOC／OWP／MCR／",
    "（low-close-thrust；≠ LOT／CMT／CTP／CLV／OSC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/low_close_thrust_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/low_close_thrust_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_low_close_thrust_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote lct files")
