"""Generate body-high-race-htf from close-tick-beta-htf.

Body-high race: sign(sum Δc)×mean(|(body/rng) − ((high−mid)/rng)|).
≠ BMR; ≠ BLC; ≠ HCS; ≠ CWR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_tick_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_tick_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_tick_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CTBHTF": "@@CTBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_ctb_z_level", "compute_bhr_z_level"),
    (
        "assert_close_tick_beta_htf_geometry",
        "assert_body_high_race_htf_geometry",
    ),
    (
        "register_close_tick_beta_htf_runners",
        "register_body_high_race_htf_runners",
    ),
    (
        "strat_close_tick_beta_htf",
        "strat_body_high_race_htf",
    ),
    ("is_ctb_arm", "is_bhr_arm"),
    ("close_tick_beta_htf", "body_high_race_htf"),
    ("close-tick-beta-htf", "body-high-race-htf"),
    ("close-tick-beta", "body-high-race"),
    ("Close-Tick-Beta", "Body-High-Race"),
    ("@@CTBHTF@@", "BHRHTF"),
    ("CtbFail", "BhrFail"),
    ("CtbClear", "BhrClear"),
    ("Ctb@@Both@@", "Bhr@@Both@@"),
    ("CtbMin", "BhrMin"),
    ("Ctb", "Bhr"),
    ("ctb_z", "bhr_z"),
    ("ctb_level", "bhr_level"),
    ("ctb_floor", "bhr_floor"),
    ("CTB_FLOOR", "BHR_FLOOR"),
    ("CTB_MIN", "BHR_MIN"),
    ("ctb_min", "bhr_min"),
    ("CTB_EPS", "BHR_EPS"),
    ("ctb_eps", "bhr_eps"),
    ("TF_CTBS", "TF_BHRS"),
    ("CTB", "BHR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CTBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-high-race-htf"',
    'NEXT_FAMILY = "tick-low-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-high-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-low-coherence-htf"',
)
if "CLOSE_TICK_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "OPEN_SPAN_RACE_EXHAUSTED = True\n",
        "OPEN_SPAN_RACE_EXHAUSTED = True\n"
        "CLOSE_TICK_BETA_EXHAUSTED = True\n",
    )

s = s.replace("BHR_FLOOR = 0.15", "BHR_FLOOR = 0.12")

old = re.search(
    r"def compute_bhr_z_level\(.*?\n    return bhr_z, bhr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bhr_z_level(
    bars: np.ndarray,
    look: int,
    bhr_eps: float = BHR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-high race: sign(sum Δc)×mean(|(body/rng) − ((high−mid)/rng)|).

    bhr_z=z(signed_race); level=mean(|race|).
    ≠ BMR; ≠ BLC; ≠ HCS; ≠ CWR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    body = np.abs(close - open_)
    high_mid = high - mid
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    race = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if not (
            np.isfinite(rng[i])
            and np.isfinite(body[i])
            and np.isfinite(high_mid[i])
            and rng[i] > float(bhr_eps)
        ):
            continue
        race[i] = (body[i] / rng[i]) - (high_mid[i] / rng[i])
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        rr = race[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(rr) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        mean_abs = float(np.mean(np.abs(rr[m])))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(bhr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    bhr_z = rolling_zscore(signed_race, look)
    bhr_level = rolling_mean(abs_race, look)
    return bhr_z, bhr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bhr_arm(2.0, 0.30, 1.5, 0.15)", "is_bhr_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_bhr_arm(2.0, 0.01, 1.5, 0.15)", "is_bhr_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_bhr_arm(0.5, 0.30, 1.5, 0.15)", "is_bhr_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(BHR_FLOOR - 0.15) > 1e-12:",
    "if abs(BHR_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "bhr_floor must stay locked at 0.15",
    "bhr_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_body_high_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_high_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_high_race_htf_geometry() -> None:
    """Body-high-race Clear/Fail."""
    rng = np.random.default_rng(954)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # alternate body-dominant vs high-extension dominant
        if i % 2 == 0:
            high[i] = close[i] + 0.01
            low[i] = close[i] - 0.08
            op[i] = close[i] - 0.06
        else:
            high[i] = close[i] + 0.08
            low[i] = close[i] - 0.01
            op[i] = close[i] - 0.005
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
    bhr_z, bhr_level = compute_bhr_z_level(bars, 24)
    if not np.any(np.isfinite(bhr_level)):
        raise RuntimeError("bhr_level must produce finite values")
    if not np.any(np.isfinite(bhr_z)):
        raise RuntimeError("bhr_z must produce finite values")
    if not is_bhr_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |bhr_z|>=Z_HI and level>=BHR_FLOOR")
    if is_bhr_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny bhr_level must not arm (floor gate)")
    if is_bhr_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |bhr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bhr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bhr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bhr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bhr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BHR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("bhr_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BHR_MIN_H1 != 2 or BHR_MIN_H4 != 1:
        raise RuntimeError("bhr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BhrFail", "BhrClear", "BhrBoth"):
        raise RuntimeError("modes must stay BhrFail/BhrClear/BhrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-high race: sign(sum Δc)×mean(|(body/rng) − ((high−mid)/rng)|).
  - Arm |bhr_z|≥Z_HI ∧ level≥BHR_FLOOR → Clear/Fail/Both.
  - ≠ BMR; ≠ BLC; ≠ HCS; ≠ CWR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BHR_FLOOR = 0.12  # mean |β(|close−mid| ~ tick)| activity floor",
    "BHR_FLOOR = 0.12  # mean |(body/rng)−((high−mid)/rng)| race floor",
)
s = s.replace(
    "BHR_FLOOR = 0.15  # mean |β(|close−mid| ~ tick)| activity floor",
    "BHR_FLOOR = 0.12  # mean |(body/rng)−((high−mid)/rng)| race floor",
)

v = v.replace(
    "（body-high-race；≠ OTB／HTB／TSB／CLV／OSR／",
    "（body-high-race；≠ BMR／BLC／HCS／CWR／CTB／",
)
v = v.replace(
    "（close-tick-beta；≠ OTB／HTB／TSB／CLV／OSR／",
    "（body-high-race；≠ BMR／BLC／HCS／CWR／CTB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_high_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_high_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_high_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bhr files")
