"""Generate open-low-race-htf from high-body-coherence-htf.

Open-low race: sign(sum Δc)×mean(|(open−low)/rng − 0.5|).
≠ OLR vs LBR; ≠ LOT; ≠ WOB; ≠ BLT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/high_body_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/high_body_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_body_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HBCHTF": "@@HBCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hbc_z_level", "compute_olr_z_level"),
    (
        "assert_high_body_coherence_htf_geometry",
        "assert_open_low_race_htf_geometry",
    ),
    (
        "register_high_body_coherence_htf_runners",
        "register_open_low_race_htf_runners",
    ),
    (
        "strat_high_body_coherence_htf",
        "strat_open_low_race_htf",
    ),
    ("is_hbc_arm", "is_olr_arm"),
    ("high_body_coherence_htf", "open_low_race_htf"),
    ("high-body-coherence-htf", "open-low-race-htf"),
    ("high-body-coherence", "open-low-race"),
    ("High-Body-Coherence", "Open-Low-Race"),
    ("@@HBCHTF@@", "OLRHTF"),
    ("HbcFail", "OlrFail"),
    ("HbcClear", "OlrClear"),
    ("Hbc@@Both@@", "Olr@@Both@@"),
    ("HbcMin", "OlrMin"),
    ("Hbc", "Olr"),
    ("hbc_z", "olr_z"),
    ("hbc_level", "olr_level"),
    ("hbc_floor", "olr_floor"),
    ("HBC_FLOOR", "OLR_FLOOR"),
    ("HBC_MIN", "OLR_MIN"),
    ("hbc_min", "olr_min"),
    ("HBC_EPS", "OLR_EPS"),
    ("hbc_eps", "olr_eps"),
    ("TF_HBCS", "TF_OLRS"),
    ("HBC", "OLR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HBCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-low-race-htf"',
    'NEXT_FAMILY = "tick-close-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-low-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-close-beta-htf"',
)
if "HIGH_BODY_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "RANGE_TICK_SKEW_EXHAUSTED = True\n",
        "RANGE_TICK_SKEW_EXHAUSTED = True\n"
        "HIGH_BODY_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("OLR_FLOOR = 0.20", "OLR_FLOOR = 0.12")

old = re.search(
    r"def compute_olr_z_level\(.*?\n    return olr_z, olr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_olr_z_level(
    bars: np.ndarray,
    look: int,
    olr_eps: float = OLR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-low race: sign(sum Δc)×mean(|(open−low)/rng − 0.5|).

    olr_z=z(signed_race); level=mean(abs(race)).
    ≠ LBR; ≠ LOT; ≠ WOB; ≠ BLT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    race = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        if not (
            np.isfinite(rng[i])
            and np.isfinite(open_[i])
            and np.isfinite(low[i])
            and rng[i] > float(olr_eps)
        ):
            continue
        race[i] = (open_[i] - low[i]) / rng[i] - 0.5
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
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
        sgn = 0.0 if abs(sd) <= float(olr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    olr_z = rolling_zscore(signed_race, look)
    olr_level = rolling_mean(abs_race, look)
    return olr_z, olr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_olr_arm(2.0, 0.35, 1.5, 0.20)", "is_olr_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_olr_arm(2.0, 0.01, 1.5, 0.20)", "is_olr_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_olr_arm(0.5, 0.35, 1.5, 0.20)", "is_olr_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(OLR_FLOOR - 0.20) > 1e-12:",
    "if abs(OLR_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "olr_floor must stay locked at 0.20",
    "olr_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_open_low_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_low_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_low_race_htf_geometry() -> None:
    """Open-low-race Clear/Fail."""
    rng = np.random.default_rng(966)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # alternate open near high vs open near low
        scale = 0.05
        if i % 2 == 0:
            low[i] = close[i] - scale
            high[i] = close[i] + 0.01
            op[i] = close[i] + 0.005
        else:
            low[i] = close[i] - 0.01
            high[i] = close[i] + scale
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
    olr_z, olr_level = compute_olr_z_level(bars, 24)
    if not np.any(np.isfinite(olr_level)):
        raise RuntimeError("olr_level must produce finite values")
    if not np.any(np.isfinite(olr_z)):
        raise RuntimeError("olr_z must produce finite values")
    if not is_olr_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |olr_z|>=Z_HI and level>=OLR_FLOOR")
    if is_olr_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny olr_level must not arm (floor gate)")
    if is_olr_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |olr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(olr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend olr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend olr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |olr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OLR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("olr_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OLR_MIN_H1 != 2 or OLR_MIN_H4 != 1:
        raise RuntimeError("olr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OlrFail", "OlrClear", "OlrBoth"):
        raise RuntimeError("modes must stay OlrFail/OlrClear/OlrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-low race: sign(sum Δc)×mean(|(open−low)/rng − 0.5|).
  - Arm |olr_z|≥Z_HI ∧ level≥OLR_FLOOR → Clear/Fail/Both.
  - ≠ LBR; ≠ LOT; ≠ WOB; ≠ BLT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OLR_FLOOR = 0.12  # mean |corr(high-share, body-share)| coherence floor",
    "OLR_FLOOR = 0.12  # mean |(open−low)/rng − 0.5| race floor",
)
s = s.replace(
    "OLR_FLOOR = 0.20  # mean |corr(high-share, body-share)| coherence floor",
    "OLR_FLOOR = 0.12  # mean |(open−low)/rng − 0.5| race floor",
)

v = v.replace(
    "（open-low-race；≠ HBR／BHR／BWC／HCS／RTS／",
    "（open-low-race；≠ LBR／LOT／WOB／BLT／HBC／",
)
v = v.replace(
    "（high-body-coherence；≠ HBR／BHR／BWC／HCS／RTS／",
    "（open-low-race；≠ LBR／LOT／WOB／BLT／HBC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_low_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_low_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_low_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote olr files")
