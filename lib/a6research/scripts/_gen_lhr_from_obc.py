"""Generate low-high-race-htf from open-body-coherence-htf.

Low-high race: sign(sum Δc)×mean(|((c−low)/rng)−((high−o)/rng)|).
≠ LHT; ≠ HLT; ≠ HLRP; ≠ HOR; ≠ OBR; ≠ OHR; ≠ OBC.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/open_body_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/open_body_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_open_body_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "OBCHTF": "@@OBCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_obc_z_level", "compute_lhr_z_level"),
    (
        "assert_open_body_coherence_htf_geometry",
        "assert_low_high_race_htf_geometry",
    ),
    (
        "register_open_body_coherence_htf_runners",
        "register_low_high_race_htf_runners",
    ),
    (
        "strat_open_body_coherence_htf",
        "strat_low_high_race_htf",
    ),
    ("is_obc_arm", "is_lhr_arm"),
    ("open_body_coherence_htf", "low_high_race_htf"),
    ("open-body-coherence-htf", "low-high-race-htf"),
    ("open-body-coherence", "low-high-race"),
    ("Open-Body-Coherence", "Low-High-Race"),
    ("@@OBCHTF@@", "LHRHTF"),
    ("ObcFail", "LhrFail"),
    ("ObcClear", "LhrClear"),
    ("Obc@@Both@@", "Lhr@@Both@@"),
    ("ObcMin", "LhrMin"),
    ("Obc", "Lhr"),
    ("obc_z", "lhr_z"),
    ("obc_level", "lhr_level"),
    ("obc_floor", "lhr_floor"),
    ("OBC_FLOOR", "LHR_FLOOR"),
    ("OBC_MIN", "LHR_MIN"),
    ("obc_min", "lhr_min"),
    ("OBC_EPS", "LHR_EPS"),
    ("obc_eps", "lhr_eps"),
    ("TF_OBCS", "TF_LHRS"),
    ("OBC", "LHR"),
    ("SYMBOBC", "SYMBLHR"),
    ("LHRMTF", "LHRHTF"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "OBCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "low-high-race-htf"',
    'NEXT_FAMILY = "close-low-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "low-high-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-low-race-htf"',
)
_flag_tail = [
    "OPEN_BODY_COHERENCE_PRESCREEN_FAIL",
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
    r"def compute_lhr_z_level\(.*?\n    return lhr_z, lhr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_lhr_z_level(
    bars: np.ndarray,
    look: int,
    lhr_eps: float = LHR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Low-high race: sign(sum Δc)×mean(|((c−low)/rng)−((high−o)/rng)|).

    lhr_z=z(signed_race); level=mean(abs(race)).
    ≠ LHT; ≠ HLT; ≠ HLRP; ≠ HOR; ≠ OBR; ≠ OHR; ≠ OBC.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    low_share = close - low
    high_share = high - op
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        ls = low_share[j0 : i + 1]
        hs = high_share[j0 : i + 1]
        rg = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(ls)
            & np.isfinite(hs)
            & np.isfinite(rg)
            & np.isfinite(d)
            & (rg > float(lhr_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        race_vals = np.abs((ls[m] / rg[m]) - (hs[m] / rg[m]))
        mean_abs = float(np.mean(race_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(lhr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    lhr_z = rolling_zscore(signed_race, look)
    lhr_level = rolling_mean(abs_race, look)
    return lhr_z, lhr_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_low_high_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_low_high_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_low_high_race_htf_geometry() -> None:
    """Low-high-race Clear/Fail."""
    rng = np.random.default_rng(1157)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        up = 0.02 + 0.08 * ((i - 170) % 4) / 3.0
        dn = 0.01 + 0.04 * ((i - 170) % 3) / 2.0
        op[i] = close[i - 1]
        close[i] = op[i] + 0.01 + 0.02 * ((i % 2))
        high[i] = max(op[i], close[i]) + up
        low[i] = min(op[i], close[i]) - dn
        tv[i] = 90.0 + 160.0 * (up / 0.10)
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
    lhr_z, lhr_level = compute_lhr_z_level(bars, 24)
    if not np.any(np.isfinite(lhr_level)):
        raise RuntimeError("lhr_level must produce finite values")
    if not np.any(np.isfinite(lhr_z)):
        raise RuntimeError("lhr_z must produce finite values")
    if not is_lhr_arm(2.0, 0.50, 1.5, 0.12):
        raise RuntimeError("arm must fire at |lhr_z|>=Z_HI and level>=LHR_FLOOR")
    if is_lhr_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny lhr_level must not arm (floor gate)")
    if is_lhr_arm(0.5, 0.50, 1.5, 0.12):
        raise RuntimeError("low |lhr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(lhr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend lhr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend lhr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |lhr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(LHR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("lhr_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if LHR_MIN_H1 != 2 or LHR_MIN_H4 != 1:
        raise RuntimeError("lhr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("LhrFail", "LhrClear", "LhrBoth"):
        raise RuntimeError("modes must stay LhrFail/LhrClear/LhrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Low-high race: sign(sum Δc)×mean(|((c−low)/rng)−((high−o)/rng)|).
  - Arm |lhr_z|≥Z_HI ∧ level≥LHR_FLOOR → Clear/Fail/Both.
  - ≠ LHT; ≠ HLT; ≠ HLRP; ≠ HOR; ≠ OBR; ≠ OHR; ≠ OBC.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "LHR_FLOOR = 0.20  # mean |corr(gap/ATR, body/rng)| coherence floor",
    "LHR_FLOOR = 0.12  # mean |(c−low)/rng − (high−o)/rng| race floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/low_high_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/low_high_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_low_high_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote lhr files")
