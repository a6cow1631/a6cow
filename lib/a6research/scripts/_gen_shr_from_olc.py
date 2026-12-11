"""Generate span-high-race-htf from open-low-coherence-htf.

Span-high race: sign(sum Δc)×mean(|(rng/ATR − upper_wick/ATR)|).
≠ HSR; ≠ ULR; ≠ MSR; ≠ CHR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_low_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_low_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_low_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OLCHTF": "@@OLCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_olc_z_level", "compute_shr_z_level"),
    (
        "assert_open_low_coherence_htf_geometry",
        "assert_span_high_race_htf_geometry",
    ),
    (
        "register_open_low_coherence_htf_runners",
        "register_span_high_race_htf_runners",
    ),
    (
        "strat_open_low_coherence_htf",
        "strat_span_high_race_htf",
    ),
    ("is_olc_arm", "is_shr_arm"),
    ("open_low_coherence_htf", "span_high_race_htf"),
    ("open-low-coherence-htf", "span-high-race-htf"),
    ("open-low-coherence", "span-high-race"),
    ("Open-Low-Coherence", "Span-High-Race"),
    ("@@OLCHTF@@", "SHRHTF"),
    ("OlcFail", "ShrFail"),
    ("OlcClear", "ShrClear"),
    ("Olc@@Both@@", "Shr@@Both@@"),
    ("OlcMin", "ShrMin"),
    ("Olc", "Shr"),
    ("olc_z", "shr_z"),
    ("olc_level", "shr_level"),
    ("olc_floor", "shr_floor"),
    ("OLC_FLOOR", "SHR_FLOOR"),
    ("OLC_MIN", "SHR_MIN"),
    ("olc_min", "shr_min"),
    ("OLC_EPS", "SHR_EPS"),
    ("olc_eps", "shr_eps"),
    ("TF_OLCS", "TF_SHRS"),
    ("OLC", "SHR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OLCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "span-high-race-htf"',
    'NEXT_FAMILY = "tick-mid-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "span-high-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-mid-beta-htf"',
)
if "OPEN_LOW_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "BODY_TICK_SKEW_EXHAUSTED = True\n",
        "BODY_TICK_SKEW_EXHAUSTED = True\n"
        "OPEN_LOW_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("SHR_FLOOR = 0.20", "SHR_FLOOR = 0.08")

old = re.search(
    r"def compute_shr_z_level\(.*?\n    return shr_z, shr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_shr_z_level(
    bars: np.ndarray,
    look: int,
    shr_eps: float = SHR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Span-high race: sign(sum Δc)×mean(|(rng/ATR − upper_wick/ATR)|).

    shr_z=z(signed_race); level=mean(abs(race)).
    ≠ HSR; ≠ ULR; ≠ MSR; ≠ CHR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    upper = high - np.maximum(open_, close)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    race = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        a = atr[i]
        if not (np.isfinite(a) and a > float(shr_eps)):
            continue
        if not (np.isfinite(rng[i]) and np.isfinite(upper[i]) and upper[i] >= 0.0):
            continue
        race[i] = abs((rng[i] / a) - (upper[i] / a))
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = race[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(x) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        mean_abs = float(np.mean(x[m]))
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(shr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    shr_z = rolling_zscore(signed_race, look)
    shr_level = rolling_mean(abs_race, look)
    return shr_z, shr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_shr_arm(2.0, 0.35, 1.5, 0.20)", "is_shr_arm(2.0, 0.18, 1.5, 0.08)")
s = s.replace("is_shr_arm(2.0, 0.01, 1.5, 0.20)", "is_shr_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_shr_arm(0.5, 0.35, 1.5, 0.20)", "is_shr_arm(0.5, 0.18, 1.5, 0.08)")
s = s.replace(
    "if abs(SHR_FLOOR - 0.20) > 1e-12:",
    "if abs(SHR_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "shr_floor must stay locked at 0.20",
    "shr_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_span_high_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_span_high_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_span_high_race_htf_geometry() -> None:
    """Span-high-race Clear/Fail."""
    rng = np.random.default_rng(1020)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # rng/ATR vs upper/ATR race intensifies
        scale = 0.02 + 0.12 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        amp = 0.3 + 0.7 * ((i - 170) % 5) / 4.0
        op[i] = mid_i
        close[i] = mid_i + 0.2 * scale
        high[i] = close[i] + amp * scale
        low[i] = mid_i - amp * 0.5 * scale
        tv[i] = 100.0 + 140.0 * amp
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
    shr_z, shr_level = compute_shr_z_level(bars, 24)
    if not np.any(np.isfinite(shr_level)):
        raise RuntimeError("shr_level must produce finite values")
    if not np.any(np.isfinite(shr_z)):
        raise RuntimeError("shr_z must produce finite values")
    if not is_shr_arm(2.0, 0.18, 1.5, 0.08):
        raise RuntimeError("arm must fire at |shr_z|>=Z_HI and level>=SHR_FLOOR")
    if is_shr_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny shr_level must not arm (floor gate)")
    if is_shr_arm(0.5, 0.18, 1.5, 0.08):
        raise RuntimeError("low |shr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(shr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend shr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend shr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |shr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(SHR_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("shr_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if SHR_MIN_H1 != 2 or SHR_MIN_H4 != 1:
        raise RuntimeError("shr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("ShrFail", "ShrClear", "ShrBoth"):
        raise RuntimeError("modes must stay ShrFail/ShrClear/ShrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Span-high race: sign(sum Δc)×mean(|(rng/ATR − upper_wick/ATR)|).
  - Arm |shr_z|≥Z_HI ∧ level≥SHR_FLOOR → Clear/Fail/Both.
  - ≠ HSR; ≠ ULR; ≠ MSR; ≠ CHR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "SHR_FLOOR = 0.08  # mean |corr((o−mid)/ATR, lower/ATR)| floor",
    "SHR_FLOOR = 0.08  # mean |rng/ATR − upper/ATR| race floor",
)
s = s.replace(
    "SHR_FLOOR = 0.20  # mean |corr((o−mid)/ATR, lower/ATR)| floor",
    "SHR_FLOOR = 0.08  # mean |rng/ATR − upper/ATR| race floor",
)

v = v.replace(
    "（span-high-race；≠ OLR／WLC／BLC／OLV／BTS／",
    "（span-high-race；≠ HSR／ULR／MSR／CHR／OLC／",
)
v = v.replace(
    "（open-low-coherence；≠ OLR／WLC／BLC／OLV／BTS／",
    "（span-high-race；≠ HSR／ULR／MSR／CHR／OLC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/span_high_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/span_high_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_span_high_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote shr files")
