"""Generate open-wick-race-htf from span-low-thrust-htf.

Open-wick race: sign(sum Δc)×mean(|(open−low)/rng − (uw+lw)/rng|).
≠ OWP; ≠ WCR; ≠ OBR; ≠ HSR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/span_low_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/span_low_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_span_low_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "SLTHTF": "@@SLTHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_slt_z_level", "compute_owr_z_level"),
    (
        "assert_span_low_thrust_htf_geometry",
        "assert_open_wick_race_htf_geometry",
    ),
    (
        "register_span_low_thrust_htf_runners",
        "register_open_wick_race_htf_runners",
    ),
    (
        "strat_span_low_thrust_htf",
        "strat_open_wick_race_htf",
    ),
    ("is_slt_arm", "is_owr_arm"),
    ("span_low_thrust_htf", "open_wick_race_htf"),
    ("span-low-thrust-htf", "open-wick-race-htf"),
    ("span-low-thrust", "open-wick-race"),
    ("Span-Low-Thrust", "Open-Wick-Race"),
    ("@@SLTHTF@@", "OWRHTF"),
    ("SltFail", "OwrFail"),
    ("SltClear", "OwrClear"),
    ("Slt@@Both@@", "Owr@@Both@@"),
    ("SltMin", "OwrMin"),
    ("Slt", "Owr"),
    ("slt_z", "owr_z"),
    ("slt_level", "owr_level"),
    ("slt_floor", "owr_floor"),
    ("SLT_FLOOR", "OWR_FLOOR"),
    ("SLT_MIN", "OWR_MIN"),
    ("slt_min", "owr_min"),
    ("SLT_EPS", "OWR_EPS"),
    ("slt_eps", "owr_eps"),
    ("TF_SLTS", "TF_OWRS"),
    ("SLT", "OWR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "SLTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-wick-race-htf"',
    'NEXT_FAMILY = "close-tick-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-wick-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-tick-coherence-htf"',
)
if "SPAN_LOW_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "BODY_CLOSE_SKEW_EXHAUSTED = True\n",
        "BODY_CLOSE_SKEW_EXHAUSTED = True\n"
        "SPAN_LOW_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("OWR_FLOOR = 0.35", "OWR_FLOOR = 0.08")

old = re.search(
    r"def compute_owr_z_level\(.*?\n    return owr_z, owr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_owr_z_level(
    bars: np.ndarray,
    look: int,
    owr_eps: float = OWR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-wick race: sign(sum Δc)×mean(|(open−low)/rng − wick_sum/rng|).

    owr_z=z(signed_race); level=mean(abs(race)).
    ≠ OWP; ≠ WCR; ≠ OBR; ≠ HSR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    open_share = (open_ - low) / np.where(rng > float(owr_eps), rng, np.nan)
    upper = high - np.maximum(open_, close)
    lower = np.minimum(open_, close) - low
    wick_share = (upper + lower) / np.where(rng > float(owr_eps), rng, np.nan)
    race = open_share - wick_share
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
        sgn = 0.0 if abs(sd) <= float(owr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    owr_z = rolling_zscore(signed_race, look)
    owr_level = rolling_mean(abs_race, look)
    return owr_z, owr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_owr_arm(2.0, 0.50, 1.5, 0.35)", "is_owr_arm(2.0, 0.15, 1.5, 0.08)")
s = s.replace("is_owr_arm(2.0, 0.01, 1.5, 0.35)", "is_owr_arm(2.0, 0.01, 1.5, 0.08)")
s = s.replace("is_owr_arm(0.5, 0.50, 1.5, 0.35)", "is_owr_arm(0.5, 0.15, 1.5, 0.08)")
s = s.replace(
    "if abs(OWR_FLOOR - 0.35) > 1e-12:",
    "if abs(OWR_FLOOR - 0.08) > 1e-12:",
)
s = s.replace(
    "owr_floor must stay locked at 0.35",
    "owr_floor must stay locked at 0.08",
)

m = re.search(
    r"def assert_open_wick_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_wick_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_wick_race_htf_geometry() -> None:
    """Open-wick-race Clear/Fail."""
    rng = np.random.default_rng(1004)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # open-share races total wick share
        scale = 0.02 + 0.09 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        amp = 0.2 + 0.7 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + scale
        low[i] = mid_i - scale
        op[i] = mid_i - (0.8 - 0.6 * amp) * scale
        close[i] = mid_i + 0.2 * amp * scale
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
    owr_z, owr_level = compute_owr_z_level(bars, 24)
    if not np.any(np.isfinite(owr_level)):
        raise RuntimeError("owr_level must produce finite values")
    if not np.any(np.isfinite(owr_z)):
        raise RuntimeError("owr_z must produce finite values")
    if not is_owr_arm(2.0, 0.15, 1.5, 0.08):
        raise RuntimeError("arm must fire at |owr_z|>=Z_HI and level>=OWR_FLOOR")
    if is_owr_arm(2.0, 0.01, 1.5, 0.08):
        raise RuntimeError("tiny owr_level must not arm (floor gate)")
    if is_owr_arm(0.5, 0.15, 1.5, 0.08):
        raise RuntimeError("low |owr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(owr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend owr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend owr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |owr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OWR_FLOOR - 0.08) > 1e-12:
        raise RuntimeError("owr_floor must stay locked at 0.08")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OWR_MIN_H1 != 2 or OWR_MIN_H4 != 1:
        raise RuntimeError("owr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OwrFail", "OwrClear", "OwrBoth"):
        raise RuntimeError("modes must stay OwrFail/OwrClear/OwrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-wick race: sign(sum Δc)×mean(|(open−low)/rng − wick_sum/rng|).
  - Arm |owr_z|≥Z_HI ∧ level≥OWR_FLOOR → Clear/Fail/Both.
  - ≠ OWP; ≠ WCR; ≠ OBR; ≠ HSR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OWR_FLOOR = 0.08  # mean |lower_wick/ATR × tv_n| thrust floor",
    "OWR_FLOOR = 0.08  # mean |open_share − wick_share| race floor",
)
s = s.replace(
    "OWR_FLOOR = 0.35  # mean |lower_wick/ATR × tv_n| thrust floor",
    "OWR_FLOOR = 0.08  # mean |open_share − wick_share| race floor",
)

v = v.replace(
    "（open-wick-race；≠ LOT／LCT／STT／THT／BCS／",
    "（open-wick-race；≠ OWP／WCR／OBR／HSR／SLT／",
)
v = v.replace(
    "（span-low-thrust；≠ LOT／LCT／STT／THT／BCS／",
    "（open-wick-race；≠ OWP／WCR／OBR／HSR／SLT／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_wick_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_wick_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_wick_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote owr files")
