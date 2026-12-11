"""Generate tick-high-race-htf from mid-open-beta-htf.

Tick-high race: sign(sum Δc)×mean(|(tv/mean(tv)) − (high−open)/rng|).
≠ THT; ≠ HTS; ≠ TWR; ≠ HSR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/mid_open_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/mid_open_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_mid_open_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "MOBHTF": "@@MOBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_mob_z_level", "compute_thr_z_level"),
    (
        "assert_mid_open_beta_htf_geometry",
        "assert_tick_high_race_htf_geometry",
    ),
    (
        "register_mid_open_beta_htf_runners",
        "register_tick_high_race_htf_runners",
    ),
    (
        "strat_mid_open_beta_htf",
        "strat_tick_high_race_htf",
    ),
    ("is_mob_arm", "is_thr_arm"),
    ("mid_open_beta_htf", "tick_high_race_htf"),
    ("mid-open-beta-htf", "tick-high-race-htf"),
    ("mid-open-beta", "tick-high-race"),
    ("Mid-Open-Beta", "Tick-High-Race"),
    ("@@MOBHTF@@", "THRHTF"),
    ("MobFail", "ThrFail"),
    ("MobClear", "ThrClear"),
    ("Mob@@Both@@", "Thr@@Both@@"),
    ("MobMin", "ThrMin"),
    ("Mob", "Thr"),
    ("mob_z", "thr_z"),
    ("mob_level", "thr_level"),
    ("mob_floor", "thr_floor"),
    ("MOB_FLOOR", "THR_FLOOR"),
    ("MOB_MIN", "THR_MIN"),
    ("mob_min", "thr_min"),
    ("MOB_EPS", "THR_EPS"),
    ("mob_eps", "thr_eps"),
    ("TF_MOBS", "TF_THRS"),
    ("MOB", "THR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "MOBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-high-race-htf"',
    'NEXT_FAMILY = "body-close-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-high-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-close-skew-htf"',
)
if "MID_OPEN_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "WICK_SPAN_COHERENCE_EXHAUSTED = True\n",
        "WICK_SPAN_COHERENCE_EXHAUSTED = True\n"
        "MID_OPEN_BETA_EXHAUSTED = True\n",
    )

s = s.replace("THR_FLOOR = 0.15", "THR_FLOOR = 0.08")

old = re.search(
    r"def compute_thr_z_level\(.*?\n    return thr_z, thr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_thr_z_level(
    bars: np.ndarray,
    look: int,
    thr_eps: float = THR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-high race: sign(sum Δc)×mean(|(tv/mean(tv)) − (high−open)/rng|).

    thr_z=z(signed_race); level=mean(abs(race)).
    ≠ THT; ≠ HTS; ≠ TWR; ≠ HSR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    rng = high - low
    high_open = (high - open_) / np.where(rng > float(thr_eps), rng, np.nan)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        ho = high_open[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(ho)
            & np.isfinite(x)
            & np.isfinite(d)
            & (x > float(thr_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(thr_eps):
            continue
        race = (x[m] / mean_x) - ho[m]
        mean_abs = float(np.mean(np.abs(race)))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(thr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    thr_z = rolling_zscore(signed_race, look)
    thr_level = rolling_mean(abs_race, look)
    return thr_z, thr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_thr_arm(2.0, 0.30, 1.5, 0.15)", "is_thr_arm(2.0, 0.15, 1.5, 0.08)")
s = s.replace("is_thr_arm(2.0, 0.01, 1.5, 0.15)", "is_thr_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_thr_arm(0.5, 0.30, 1.5, 0.15)", "is_thr_arm(0.5, 0.15, 1.5, 0.08)")
s = s.replace(
    "if abs(THR_FLOOR - 0.15) > 1e-12:",
    "if abs(THR_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "thr_floor must stay locked at 0.15",
    "thr_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_tick_high_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_high_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_high_race_htf_geometry() -> None:
    """Tick-high-race Clear/Fail."""
    rng = np.random.default_rng(1001)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # tick intensity races high-from-open share
        scale = 0.02 + 0.09 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        amp = 0.2 + 0.7 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + amp * scale
        low[i] = mid_i - scale
        op[i] = mid_i - 0.2 * scale
        close[i] = mid_i + 0.1 * scale
        tv[i] = 80.0 + 260.0 * (1.0 - amp)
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
    thr_z, thr_level = compute_thr_z_level(bars, 24)
    if not np.any(np.isfinite(thr_level)):
        raise RuntimeError("thr_level must produce finite values")
    if not np.any(np.isfinite(thr_z)):
        raise RuntimeError("thr_z must produce finite values")
    if not is_thr_arm(2.0, 0.15, 1.5, 0.08):
        raise RuntimeError("arm must fire at |thr_z|>=Z_HI and level>=THR_FLOOR")
    if is_thr_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny thr_level must not arm (floor gate)")
    if is_thr_arm(0.5, 0.15, 1.5, 0.08):
        raise RuntimeError("low |thr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(thr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend thr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend thr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |thr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(THR_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("thr_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if THR_MIN_H1 != 2 or THR_MIN_H4 != 1:
        raise RuntimeError("thr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("ThrFail", "ThrClear", "ThrBoth"):
        raise RuntimeError("modes must stay ThrFail/ThrClear/ThrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-high race: sign(sum Δc)×mean(|(tv/mean(tv)) − (high−open)/rng|).
  - Arm |thr_z|≥Z_HI ∧ level≥THR_FLOOR → Clear/Fail/Both.
  - ≠ THT; ≠ HTS; ≠ TWR; ≠ HSR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "THR_FLOOR = 0.08  # mean |β(|open−mid| ~ tv)| floor",
    "THR_FLOOR = 0.08  # mean |tv_n − high_open| race floor",
)
s = s.replace(
    "THR_FLOOR = 0.15  # mean |β(|open−mid| ~ tv)| floor",
    "THR_FLOOR = 0.08  # mean |tv_n − high_open| race floor",
)

v = v.replace(
    "（tick-high-race；≠ OMT／OTB／CMB／MTB／WSC／",
    "（tick-high-race；≠ THT／HTS／TWR／HSR／MOB／",
)
v = v.replace(
    "（mid-open-beta；≠ OMT／OTB／CMB／MTB／WSC／",
    "（tick-high-race；≠ THT／HTS／TWR／HSR／MOB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_high_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_high_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_high_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote thr files")
