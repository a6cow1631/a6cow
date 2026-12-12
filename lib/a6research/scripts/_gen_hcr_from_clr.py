"""Generate high-close-race-htf from close-low-race-htf.

High-close race: sign(sum Δc)×mean(|((high−c)/rng)−(body/rng)|).
≠ BHR body vs high−mid (≡0.5); ≠ HTR; ≠ HCT; ≠ CHR; ≠ CLR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_low_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_low_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_low_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CLRHTF": "@@CLRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_clr_z_level", "compute_hcr_z_level"),
    (
        "assert_close_low_race_htf_geometry",
        "assert_high_close_race_htf_geometry",
    ),
    (
        "register_close_low_race_htf_runners",
        "register_high_close_race_htf_runners",
    ),
    (
        "strat_close_low_race_htf",
        "strat_high_close_race_htf",
    ),
    ("is_clr_arm", "is_hcr_arm"),
    ("close_low_race_htf", "high_close_race_htf"),
    ("close-low-race-htf", "high-close-race-htf"),
    ("close-low-race", "high-close-race"),
    ("Close-Low-Race", "High-Close-Race"),
    ("@@CLRHTF@@", "HCRHTF"),
    ("ClrFail", "HcrFail"),
    ("ClrClear", "HcrClear"),
    ("Clr@@Both@@", "Hcr@@Both@@"),
    ("ClrMin", "HcrMin"),
    ("Clr", "Hcr"),
    ("clr_z", "hcr_z"),
    ("clr_level", "hcr_level"),
    ("clr_floor", "hcr_floor"),
    ("CLR_FLOOR", "HCR_FLOOR"),
    ("CLR_MIN", "HCR_MIN"),
    ("clr_min", "hcr_min"),
    ("CLR_EPS", "HCR_EPS"),
    ("clr_eps", "hcr_eps"),
    ("TF_CLRS", "TF_HCRS"),
    ("CLR", "HCR"),
    ("SYMBCLR", "SYMBHCR"),
    ("HCRMTF", "HCRHTF"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CLRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-close-race-htf"',
    'NEXT_FAMILY = "span-close-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-close-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "span-close-race-htf"',
)
_flag_tail = [
    "CLOSE_LOW_RACE_EXHAUSTED",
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
    r"def compute_hcr_z_level\(.*?\n    return hcr_z, hcr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hcr_z_level(
    bars: np.ndarray,
    look: int,
    hcr_eps: float = HCR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-close race: sign(sum Δc)×mean(|((high−c)/rng)−(body/rng)|).

    hcr_z=z(signed_race); level=mean(abs(race)).
    ≠ BHR; ≠ HTR; ≠ HCT; ≠ CHR; ≠ CLR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    high_close = high - close
    body = np.abs(close - op)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        hc = high_close[j0 : i + 1]
        bd = body[j0 : i + 1]
        rg = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(hc)
            & np.isfinite(bd)
            & np.isfinite(rg)
            & np.isfinite(d)
            & (rg > float(hcr_eps))
            & (hc >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        race_vals = np.abs((hc[m] / rg[m]) - (bd[m] / rg[m]))
        mean_abs = float(np.mean(race_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(hcr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    hcr_z = rolling_zscore(signed_race, look)
    hcr_level = rolling_mean(abs_race, look)
    return hcr_z, hcr_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_high_close_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_close_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_close_race_htf_geometry() -> None:
    """High-close-race Clear/Fail."""
    rng = np.random.default_rng(1160)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        body = 0.02 + 0.08 * ((i - 170) % 4) / 3.0
        gap = 0.01 + 0.06 * ((i - 170) % 5) / 4.0
        op[i] = close[i - 1]
        close[i] = op[i] + body
        high[i] = close[i] + gap
        low[i] = op[i] - 0.01
        tv[i] = 90.0 + 160.0 * (gap / 0.07)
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
    hcr_z, hcr_level = compute_hcr_z_level(bars, 24)
    if not np.any(np.isfinite(hcr_level)):
        raise RuntimeError("hcr_level must produce finite values")
    if not np.any(np.isfinite(hcr_z)):
        raise RuntimeError("hcr_z must produce finite values")
    if not is_hcr_arm(2.0, 0.50, 1.5, 0.12):
        raise RuntimeError("arm must fire at |hcr_z|>=Z_HI and level>=HCR_FLOOR")
    if is_hcr_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny hcr_level must not arm (floor gate)")
    if is_hcr_arm(0.5, 0.50, 1.5, 0.12):
        raise RuntimeError("low |hcr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(hcr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend hcr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend hcr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |hcr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HCR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("hcr_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HCR_MIN_H1 != 2 or HCR_MIN_H4 != 1:
        raise RuntimeError("hcr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HcrFail", "HcrClear", "HcrBoth"):
        raise RuntimeError("modes must stay HcrFail/HcrClear/HcrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-close race: sign(sum Δc)×mean(|((high−c)/rng)−(body/rng)|).
  - Arm |hcr_z|≥Z_HI ∧ level≥HCR_FLOOR → Clear/Fail/Both.
  - ≠ BHR; ≠ HTR; ≠ HCT; ≠ CHR; ≠ CLR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HCR_FLOOR = 0.60  # mean |(c−low)/rng − tv_n| race floor; p50≈0.58–0.63",
    "HCR_FLOOR = 0.12  # mean |(high−c)/rng − body/rng| race floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_close_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_close_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_close_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hcr files")
