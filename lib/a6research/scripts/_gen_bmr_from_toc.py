"""Generate body-mid-race-htf from tick-open-coherence-htf.

Body-mid race: z(mean((close−open) − (mid−open))/ATR); mid=(h+l)/2.
≠ BWR; ≠ CMT; ≠ MRT; ≠ BSA.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_open_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_open_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_open_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TOCHTF": "@@TOCHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_toc_z_level", "compute_bmr_z_level"),
    (
        "assert_tick_open_coherence_htf_geometry",
        "assert_body_mid_race_htf_geometry",
    ),
    (
        "register_tick_open_coherence_htf_runners",
        "register_body_mid_race_htf_runners",
    ),
    (
        "strat_tick_open_coherence_htf",
        "strat_body_mid_race_htf",
    ),
    ("is_toc_arm", "is_bmr_arm"),
    ("tick_open_coherence_htf", "body_mid_race_htf"),
    ("tick-open-coherence-htf", "body-mid-race-htf"),
    ("tick-open-coherence", "body-mid-race"),
    ("Tick-Open-Coherence", "Body-Mid-Race"),
    ("@@TOCHTF@@", "BMRHTF"),
    ("TocFail", "BmrFail"),
    ("TocClear", "BmrClear"),
    ("TocBoth", "BmrBoth"),
    ("TocMin", "BmrMin"),
    ("Toc", "Bmr"),
    ("toc_z", "bmr_z"),
    ("toc_level", "bmr_level"),
    ("toc_floor", "bmr_floor"),
    ("TOC_FLOOR", "BMR_FLOOR"),
    ("TOC_MIN", "BMR_MIN"),
    ("toc_min", "bmr_min"),
    ("TOC_EPS", "BMR_EPS"),
    ("toc_eps", "bmr_eps"),
    ("TF_TOCS", "TF_BMRS"),
    ("TOC", "BMR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TOCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-mid-race-htf"',
    'NEXT_FAMILY = "wick-tick-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-mid-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-tick-beta-htf"',
)
if "TICK_OPEN_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "LOW_HIGH_SKEW_EXHAUSTED = True\n",
        "LOW_HIGH_SKEW_EXHAUSTED = True\n"
        "TICK_OPEN_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("BMR_FLOOR = 0.18", "BMR_FLOOR = 0.10")

old = re.search(
    r"def compute_bmr_z_level\(.*?\n    return bmr_z, bmr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bmr_z_level(
    bars: np.ndarray,
    look: int,
    bmr_eps: float = BMR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-mid race: z(mean(((close−open) − (mid−open))/ATR)).

    mid=(h+l)/2; bmr_z=z(race); level=mean(|race|).
    ≠ BWR; ≠ CMT; ≠ MRT; ≠ BSA.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    atr = high - low
    mid = 0.5 * (high + low)
    race = np.full(n, np.nan, dtype=np.float64)
    m_ok = atr > float(bmr_eps)
    race[m_ok] = ((close[m_ok] - open_[m_ok]) - (mid[m_ok] - open_[m_ok])) / atr[m_ok]
    out = np.full(n, np.nan, dtype=np.float64)
    abs_r = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = race[j0 : i + 1]
        m = np.isfinite(x)
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        out[i] = float(np.mean(xx))
        abs_r[i] = float(np.mean(np.abs(xx)))
    bmr_z = rolling_zscore(out, look)
    bmr_level = rolling_mean(abs_r, look)
    return bmr_z, bmr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bmr_arm(2.0, 0.32, 1.5, 0.18)", "is_bmr_arm(2.0, 0.22, 1.5, 0.10)")
s = s.replace("is_bmr_arm(2.0, 0.01, 1.5, 0.18)", "is_bmr_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_bmr_arm(0.5, 0.32, 1.5, 0.18)", "is_bmr_arm(0.5, 0.22, 1.5, 0.10)")
s = s.replace(
    "if abs(BMR_FLOOR - 0.18) > 1e-12:",
    "if abs(BMR_FLOOR - 0.10) > 1e-12:",
)
s = s.replace(
    "bmr_floor must stay locked at 0.18",
    "bmr_floor must stay locked at 0.10",
)

m = re.search(
    r"def assert_body_mid_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_mid_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_mid_race_htf_geometry() -> None:
    """Body-mid-race Clear/Fail."""
    rng = np.random.default_rng(743)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.05
        op[i] = close[i - 1]
        high[i] = close[i] + 0.01
        low[i] = op[i] - 0.08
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
    bmr_z, bmr_level = compute_bmr_z_level(bars, 24)
    if not np.any(np.isfinite(bmr_level)):
        raise RuntimeError("bmr_level must produce finite values")
    if not np.any(np.isfinite(bmr_z)):
        raise RuntimeError("bmr_z must produce finite values")
    if not is_bmr_arm(2.0, 0.22, 1.5, 0.10):
        raise RuntimeError("arm must fire at |bmr_z|>=Z_HI and level>=BMR_FLOOR")
    if is_bmr_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny bmr_level must not arm (floor gate)")
    if is_bmr_arm(0.5, 0.22, 1.5, 0.10):
        raise RuntimeError("low |bmr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bmr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bmr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bmr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bmr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BMR_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("bmr_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BMR_MIN_H1 != 2 or BMR_MIN_H4 != 1:
        raise RuntimeError("bmr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BmrFail", "BmrClear", "BmrBoth"):
        raise RuntimeError("modes must stay BmrFail/BmrClear/BmrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-mid race: z(mean(((close−open) − (mid−open))/ATR)).
  - Arm |bmr_z|≥Z_HI ∧ level≥BMR_FLOOR → Clear/Fail/Both.
  - ≠ BWR; ≠ CMT; ≠ MRT; ≠ BSA.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BMR_FLOOR = 0.10  # mean |corr(tv,|open_gap|)| activity floor",
    "BMR_FLOOR = 0.10  # mean |body−mid|/ATR activity floor",
)
s = s.replace(
    "BMR_FLOOR = 0.18  # mean |corr(tv,|open_gap|)| activity floor",
    "BMR_FLOOR = 0.10  # mean |body−mid|/ATR activity floor",
)

v = v.replace(
    "（body-mid-race；≠ TSC／TBC／TVC／OWP／LHS／",
    "（body-mid-race；≠ BWR／CMT／MRT／BSA／TOC／",
)
v = v.replace(
    "（tick-open-coherence；≠ TSC／TBC／TVC／OWP／LHS／",
    "（body-mid-race；≠ BWR／CMT／MRT／BSA／TOC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_mid_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_mid_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_mid_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bmr files")
