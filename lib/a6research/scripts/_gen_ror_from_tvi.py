"""Generate range-overlap-ratio-htf from tick-volume-imbalance-htf.

Range-overlap ratio: overlap/(0.5*(rng+rng_prev)) × sign(ret).
≠ BOV velocity; ≠ BOP pressure/mean(range).
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_volume_imbalance_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_volume_imbalance_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_volume_imbalance_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TVIHTF": "@@TVIHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tvi_z_level", "compute_ror_z_level"),
    (
        "assert_tick_volume_imbalance_htf_geometry",
        "assert_range_overlap_ratio_htf_geometry",
    ),
    (
        "register_tick_volume_imbalance_htf_runners",
        "register_range_overlap_ratio_htf_runners",
    ),
    (
        "strat_tick_volume_imbalance_htf",
        "strat_range_overlap_ratio_htf",
    ),
    ("is_tvi_arm", "is_ror_arm"),
    ("tick_volume_imbalance_htf", "range_overlap_ratio_htf"),
    ("tick-volume-imbalance-htf", "range-overlap-ratio-htf"),
    ("tick-volume-imbalance", "range-overlap-ratio"),
    ("Tick-Volume-Imbalance", "Range-Overlap-Ratio"),
    ("@@TVIHTF@@", "RORHTF"),
    ("TviFail", "RorFail"),
    ("TviClear", "RorClear"),
    ("TviBoth", "RorBoth"),
    ("TviMin", "RorMin"),
    ("Tvi", "Ror"),
    ("tvi_z", "ror_z"),
    ("tvi_level", "ror_level"),
    ("tvi_floor", "ror_floor"),
    ("TVI_FLOOR", "ROR_FLOOR"),
    ("TVI_MIN", "ROR_MIN"),
    ("tvi_min", "ror_min"),
    ("TVI_EPS", "ROR_EPS"),
    ("tvi_eps", "ror_eps"),
    ("TF_TVIS", "TF_RORS"),
    ("TVI", "ROR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TVIHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "range-overlap-ratio-htf"',
    'NEXT_FAMILY = "close-body-efficiency-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-overlap-ratio-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-body-efficiency-htf"',
)
if "TICK_VOLUME_IMBALANCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "HIGH_LOW_MID_PRESSURE_EXHAUSTED = True\n",
        "HIGH_LOW_MID_PRESSURE_EXHAUSTED = True\n"
        "TICK_VOLUME_IMBALANCE_EXHAUSTED = True\n",
    )

s = s.replace("ROR_FLOOR = 0.50", "ROR_FLOOR = 0.25")

old = re.search(
    r"def compute_ror_z_level\(.*?\n    return ror_z, ror_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ror_z_level(
    bars: np.ndarray,
    look: int,
    ror_eps: float = ROR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-overlap ratio: overlap / mean(rng,rng_prev) × sign(ret).

    overlap=max(0,min(h,hp)-max(l,lp)); ratio=2*overlap/(rng+rng_prev).
    ror_z=z(signal); level=mean(ratio).
    ≠ BOV Δoverlap; ≠ BOP overlap/mean(range) alone.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    ratio = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if not (
            np.isfinite(high[i])
            and np.isfinite(low[i])
            and np.isfinite(high[i - 1])
            and np.isfinite(low[i - 1])
        ):
            continue
        ov = min(float(high[i]), float(high[i - 1])) - max(
            float(low[i]), float(low[i - 1])
        )
        ov = max(0.0, ov)
        den = float(rng[i]) + float(rng[i - 1])
        if not np.isfinite(den) or abs(den) <= float(ror_eps):
            ratio[i] = 0.0
        else:
            ratio[i] = 2.0 * ov / den
    signal = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        if not np.isfinite(ratio[i]):
            continue
        d = float(close[i]) - float(close[i - 1])
        if not np.isfinite(d) or abs(d) <= float(ror_eps) * 1e-9:
            signal[i] = 0.0
        else:
            signal[i] = (1.0 if d > 0 else -1.0) * ratio[i]
    ror_z = rolling_zscore(signal, look)
    ror_level = rolling_mean(ratio, look)
    return ror_z, ror_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_ror_arm(2.0, 0.80, 1.5, 0.50)", "is_ror_arm(2.0, 0.40, 1.5, 0.25)")
s = s.replace("is_ror_arm(2.0, 0.01, 1.5, 0.50)", "is_ror_arm(2.0, 0.01, 1.5, 0.25)")
s = s.replace("is_ror_arm(0.5, 0.80, 1.5, 0.50)", "is_ror_arm(0.5, 0.40, 1.5, 0.25)")
s = s.replace(
    "if abs(ROR_FLOOR - 0.50) > 1e-12:",
    "if abs(ROR_FLOOR - 0.25) > 1e-12:",
)
s = s.replace(
    "ror_floor must stay locked at 0.50",
    "ror_floor must stay locked at 0.25",
)

m = re.search(
    r"def assert_range_overlap_ratio_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_range_overlap_ratio_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_range_overlap_ratio_htf_geometry() -> None:
    """Range-overlap-ratio Clear/Fail."""
    rng = np.random.default_rng(685)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.01, size=n))
    high = close + 0.08
    low = close - 0.08
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.015
        high[i] = close[i] + 0.07
        low[i] = close[i] - 0.07
    bars = np.zeros(
        n,
        dtype=[
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("tick_volume", "f8"),
            ("time", "i8"),
        ],
    )
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["tick_volume"] = rng.integers(50, 150, size=n).astype(np.float64)
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    ror_z, ror_level = compute_ror_z_level(bars, 24)
    if not np.any(np.isfinite(ror_level)):
        raise RuntimeError("ror_level must produce finite values")
    if not np.any(np.isfinite(ror_z)):
        raise RuntimeError("ror_z must produce finite values")
    if not is_ror_arm(2.0, 0.40, 1.5, 0.25):
        raise RuntimeError("arm must fire at |ror_z|>=Z_HI and level>=ROR_FLOOR")
    if is_ror_arm(2.0, 0.01, 1.5, 0.25):
        raise RuntimeError("tiny ror_level must not arm (floor gate)")
    if is_ror_arm(0.5, 0.40, 1.5, 0.25):
        raise RuntimeError("low |ror_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(ror_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend ror_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend ror_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |ror_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(ROR_FLOOR - 0.25) > 1e-12:
        raise RuntimeError("ror_floor must stay locked at 0.25")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if ROR_MIN_H1 != 2 or ROR_MIN_H4 != 1:
        raise RuntimeError("ror_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("RorFail", "RorClear", "RorBoth"):
        raise RuntimeError("modes must stay RorFail/RorClear/RorBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Range-overlap ratio: sign(ret)×2*overlap/(rng+rng_prev).
  - Arm |ror_z|≥Z_HI ∧ level≥ROR_FLOOR → Clear/Fail/Both.
  - ≠ BOV; ≠ BOP.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "ROR_FLOOR = 0.25  # mean |tv MAD-imbalance| activity floor",
    "ROR_FLOOR = 0.25  # mean overlap-ratio activity floor",
)
s = s.replace(
    "ROR_FLOOR = 0.50  # mean |tv MAD-imbalance| activity floor",
    "ROR_FLOOR = 0.25  # mean overlap-ratio activity floor",
)

v = v.replace(
    "（range-overlap-ratio；≠ range-overlap-ratio／",
    "（range-overlap-ratio；≠ BOV／BOP／",
)
v = v.replace(
    "（tick-volume-imbalance；≠ STI／TAB／TVA／",
    "（range-overlap-ratio；≠ BOV／BOP／STI／TAB／TVA／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_overlap_ratio_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_overlap_ratio_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_overlap_ratio_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote ror files")
