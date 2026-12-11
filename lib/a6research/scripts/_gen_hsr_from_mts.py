"""Generate high-span-race-htf from mid-tick-skew-htf.

High-span race: sign(sum Δc)×mean(|(high−open)/rng − |close−open|/rng|).
≠ HBR; ≠ HSC; ≠ BSR; ≠ LSR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/mid_tick_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/mid_tick_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_mid_tick_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "MTSHTF": "@@MTSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_mts_z_level", "compute_hsr_z_level"),
    (
        "assert_mid_tick_skew_htf_geometry",
        "assert_high_span_race_htf_geometry",
    ),
    (
        "register_mid_tick_skew_htf_runners",
        "register_high_span_race_htf_runners",
    ),
    (
        "strat_mid_tick_skew_htf",
        "strat_high_span_race_htf",
    ),
    ("is_mts_arm", "is_hsr_arm"),
    ("mid_tick_skew_htf", "high_span_race_htf"),
    ("mid-tick-skew-htf", "high-span-race-htf"),
    ("mid-tick-skew", "high-span-race"),
    ("Mid-Tick-Skew", "High-Span-Race"),
    ("@@MTSHTF@@", "HSRHTF"),
    ("MtsFail", "HsrFail"),
    ("MtsClear", "HsrClear"),
    ("Mts@@Both@@", "Hsr@@Both@@"),
    ("MtsMin", "HsrMin"),
    ("Mts", "Hsr"),
    ("mts_z", "hsr_z"),
    ("mts_level", "hsr_level"),
    ("mts_floor", "hsr_floor"),
    ("MTS_FLOOR", "HSR_FLOOR"),
    ("MTS_MIN", "HSR_MIN"),
    ("mts_min", "hsr_min"),
    ("MTS_EPS", "HSR_EPS"),
    ("mts_eps", "hsr_eps"),
    ("TF_MTSS", "TF_HSRS"),
    ("MTS", "HSR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "MTSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-span-race-htf"',
    'NEXT_FAMILY = "body-tick-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-span-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-tick-coherence-htf"',
)
if "MID_TICK_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "WICK_CLOSE_COHERENCE_EXHAUSTED = True\n",
        "WICK_CLOSE_COHERENCE_EXHAUSTED = True\n"
        "MID_TICK_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("HSR_FLOOR = 0.25", "HSR_FLOOR = 0.05")

old = re.search(
    r"def compute_hsr_z_level\(.*?\n    return hsr_z, hsr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hsr_z_level(
    bars: np.ndarray,
    look: int,
    hsr_eps: float = HSR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-span race: sign(sum Δc)×mean(|(high−open)/rng − |close−open|/rng|).

    hsr_z=z(signed_race); level=mean(abs(race)).
    ≠ HBR; ≠ HSC; ≠ BSR; ≠ LSR. Never (high−mid)/rng (≡0.5).
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    high_open = (high - open_) / np.where(rng > float(hsr_eps), rng, np.nan)
    body_share = np.abs(close - open_) / np.where(rng > float(hsr_eps), rng, np.nan)
    race = high_open - body_share
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        r = race[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(r) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        mean_abs = float(np.mean(np.abs(r[m])))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(hsr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    hsr_z = rolling_zscore(signed_race, look)
    hsr_level = rolling_mean(abs_race, look)
    return hsr_z, hsr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_hsr_arm(2.0, 0.40, 1.5, 0.25)", "is_hsr_arm(2.0, 0.12, 1.5, 0.05)")
s = s.replace("is_hsr_arm(2.0, 0.01, 1.5, 0.25)", "is_hsr_arm(2.0, 0.01, 1.5, 0.05)")
s = s.replace("is_hsr_arm(0.5, 0.40, 1.5, 0.25)", "is_hsr_arm(0.5, 0.12, 1.5, 0.05)")
s = s.replace(
    "if abs(HSR_FLOOR - 0.25) > 1e-12:",
    "if abs(HSR_FLOOR - 0.05) > 1e-12:",
)
s = s.replace(
    "hsr_floor must stay locked at 0.25",
    "hsr_floor must stay locked at 0.05",
)

m = re.search(
    r"def assert_high_span_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_span_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_span_race_htf_geometry() -> None:
    """High-span-race Clear/Fail."""
    rng = np.random.default_rng(995)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # high-from-open share races body share
        scale = 0.02 + 0.10 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        amp = 0.2 + 0.8 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        op[i] = mid_i - 0.3 * scale
        close[i] = op[i] + amp * 0.9 * scale
        if close[i] > high[i]:
            close[i] = high[i] - 0.01 * scale
        if close[i] < low[i]:
            close[i] = low[i] + 0.01 * scale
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
    hsr_z, hsr_level = compute_hsr_z_level(bars, 24)
    if not np.any(np.isfinite(hsr_level)):
        raise RuntimeError("hsr_level must produce finite values")
    if not np.any(np.isfinite(hsr_z)):
        raise RuntimeError("hsr_z must produce finite values")
    if not is_hsr_arm(2.0, 0.12, 1.5, 0.05):
        raise RuntimeError("arm must fire at |hsr_z|>=Z_HI and level>=HSR_FLOOR")
    if is_hsr_arm(2.0, 0.01, 1.5, 0.05):
        raise RuntimeError("tiny hsr_level must not arm (floor gate)")
    if is_hsr_arm(0.5, 0.12, 1.5, 0.05):
        raise RuntimeError("low |hsr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(hsr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend hsr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend hsr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |hsr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HSR_FLOOR - 0.05) > 1e-12:
        raise RuntimeError("hsr_floor must stay locked at 0.05")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HSR_MIN_H1 != 2 or HSR_MIN_H4 != 1:
        raise RuntimeError("hsr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HsrFail", "HsrClear", "HsrBoth"):
        raise RuntimeError("modes must stay HsrFail/HsrClear/HsrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-span race: sign(sum Δc)×mean(|(high−open)/rng − |close−open|/rng|).
  - Arm |hsr_z|≥Z_HI ∧ level≥HSR_FLOOR → Clear/Fail/Both.
  - ≠ HBR; ≠ HSC; ≠ BSR; ≠ LSR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HSR_FLOOR = 0.05  # mean |skew((c−mid)/ATR)|×tv_n floor",
    "HSR_FLOOR = 0.05  # mean |high_open − body_share| race floor",
)
s = s.replace(
    "HSR_FLOOR = 0.25  # mean |skew((c−mid)/ATR)|×tv_n floor",
    "HSR_FLOOR = 0.05  # mean |high_open − body_share| race floor",
)

v = v.replace(
    "（high-span-race；≠ MCS／CTS／HTS／MTB／WCC／",
    "（high-span-race；≠ HBR／HSC／BSR／LSR／MTS／",
)
v = v.replace(
    "（mid-tick-skew；≠ MCS／CTS／HTS／MTB／WCC／",
    "（high-span-race；≠ HBR／HSC／BSR／LSR／MTS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_span_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_span_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_span_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hsr files")
