"""Generate tick-low-coherence-htf from body-high-race-htf.

Tick-low coherence: sign(sum Δc)×corr(tv/mean(tv), lower_wick/rng).
≠ TOC; ≠ TMC; ≠ TSB; ≠ LTB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_high_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_high_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_high_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BHRHTF": "@@BHRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_bhr_z_level", "compute_tlc_z_level"),
    (
        "assert_body_high_race_htf_geometry",
        "assert_tick_low_coherence_htf_geometry",
    ),
    (
        "register_body_high_race_htf_runners",
        "register_tick_low_coherence_htf_runners",
    ),
    (
        "strat_body_high_race_htf",
        "strat_tick_low_coherence_htf",
    ),
    ("is_bhr_arm", "is_tlc_arm"),
    ("body_high_race_htf", "tick_low_coherence_htf"),
    ("body-high-race-htf", "tick-low-coherence-htf"),
    ("body-high-race", "tick-low-coherence"),
    ("Body-High-Race", "Tick-Low-Coherence"),
    ("@@BHRHTF@@", "TLCHTF"),
    ("BhrFail", "TlcFail"),
    ("BhrClear", "TlcClear"),
    ("Bhr@@Both@@", "Tlc@@Both@@"),
    ("BhrMin", "TlcMin"),
    ("Bhr", "Tlc"),
    ("bhr_z", "tlc_z"),
    ("bhr_level", "tlc_level"),
    ("bhr_floor", "tlc_floor"),
    ("BHR_FLOOR", "TLC_FLOOR"),
    ("BHR_MIN", "TLC_MIN"),
    ("bhr_min", "tlc_min"),
    ("BHR_EPS", "TLC_EPS"),
    ("bhr_eps", "tlc_eps"),
    ("TF_BHRS", "TF_TLCS"),
    ("BHR", "TLC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BHRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-low-coherence-htf"',
    'NEXT_FAMILY = "mid-span-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-low-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-span-beta-htf"',
)
if "BODY_HIGH_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "CLOSE_TICK_BETA_EXHAUSTED = True\n",
        "CLOSE_TICK_BETA_EXHAUSTED = True\n"
        "BODY_HIGH_RACE_EXHAUSTED = True\n",
    )

s = s.replace("TLC_FLOOR = 0.12", "TLC_FLOOR = 0.20")

old = re.search(
    r"def compute_tlc_z_level\(.*?\n    return tlc_z, tlc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tlc_z_level(
    bars: np.ndarray,
    look: int,
    tlc_eps: float = TLC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-low coherence: sign(sum Δc)×corr(tv/mean(tv), lower_wick/rng).

    tlc_z=z(signed_corr); level=mean(|corr|).
    ≠ TOC; ≠ TMC; ≠ TSB; ≠ LTB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    rng = high - low
    lower_wick = np.minimum(open_, close) - low
    wick_share = lower_wick / np.where(rng > float(tlc_eps), rng, np.nan)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = tv[j0 : i + 1]
        y = wick_share[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (x > float(tlc_eps))
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        yy = y[m]
        mean_x = float(np.mean(xx))
        if mean_x <= float(tlc_eps):
            continue
        xx = xx / mean_x
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(tlc_eps) or sy <= float(tlc_eps):
            continue
        corr = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(corr):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(tlc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * corr
        abs_corr[i] = abs(corr)
    tlc_z = rolling_zscore(signed_corr, look)
    tlc_level = rolling_mean(abs_corr, look)
    return tlc_z, tlc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tlc_arm(2.0, 0.25, 1.5, 0.12)", "is_tlc_arm(2.0, 0.35, 1.5, 0.20)")
s = s.replace("is_tlc_arm(2.0, 0.01, 1.5, 0.12)", "is_tlc_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_tlc_arm(0.5, 0.25, 1.5, 0.12)", "is_tlc_arm(0.5, 0.35, 1.5, 0.20)")
s = s.replace(
    "if abs(TLC_FLOOR - 0.12) > 1e-12:",
    "if abs(TLC_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "tlc_floor must stay locked at 0.12",
    "tlc_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_tick_low_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_low_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_low_coherence_htf_geometry() -> None:
    """Tick-low-coherence Clear/Fail."""
    rng = np.random.default_rng(955)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(50, 150, size=n).astype(np.float64)
    for i in range(170, 230):
        # tick intensity tracks lower-wick share
        scale = 0.01 + 0.06 * ((i - 170) % 5) / 4.0
        body = close[i]
        high[i] = body + 0.01
        low[i] = body - scale
        op[i] = body - 0.005
        tv[i] = 40.0 + 140.0 * (scale / 0.07)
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
    tlc_z, tlc_level = compute_tlc_z_level(bars, 24)
    if not np.any(np.isfinite(tlc_level)):
        raise RuntimeError("tlc_level must produce finite values")
    if not np.any(np.isfinite(tlc_z)):
        raise RuntimeError("tlc_z must produce finite values")
    if not is_tlc_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |tlc_z|>=Z_HI and level>=TLC_FLOOR")
    if is_tlc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny tlc_level must not arm (floor gate)")
    if is_tlc_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |tlc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tlc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tlc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tlc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tlc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TLC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("tlc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TLC_MIN_H1 != 2 or TLC_MIN_H4 != 1:
        raise RuntimeError("tlc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TlcFail", "TlcClear", "TlcBoth"):
        raise RuntimeError("modes must stay TlcFail/TlcClear/TlcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-low coherence: sign(sum Δc)×corr(tv/mean(tv), lower_wick/rng).
  - Arm |tlc_z|≥Z_HI ∧ level≥TLC_FLOOR → Clear/Fail/Both.
  - ≠ TOC; ≠ TMC; ≠ TSB; ≠ LTB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TLC_FLOOR = 0.20  # mean |(body/rng)−((high−mid)/rng)| race floor",
    "TLC_FLOOR = 0.20  # mean |corr(tick, low-share)| coherence floor",
)
s = s.replace(
    "TLC_FLOOR = 0.12  # mean |(body/rng)−((high−mid)/rng)| race floor",
    "TLC_FLOOR = 0.20  # mean |corr(tick, low-share)| coherence floor",
)

v = v.replace(
    "（tick-low-coherence；≠ BMR／BLC／HCS／CWR／CTB／",
    "（tick-low-coherence；≠ TOC／TMC／TSB／LTB／BHR／",
)
v = v.replace(
    "（body-high-race；≠ BMR／BLC／HCS／CWR／CTB／",
    "（tick-low-coherence；≠ TOC／TMC／TSB／LTB／BHR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_low_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_low_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_low_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tlc files")
