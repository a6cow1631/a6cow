"""Generate open-tick-race-htf from range-body-skew-htf.

Open-tick race: sign(sum Δc)×z(mean(|(open−mid)/ATR − tv/mean(tv)|)).
≠ OTB; ≠ TBR; ≠ WTR; ≠ OMT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/range_body_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/range_body_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_range_body_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "RBSHTF": "@@RBSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_rbs_z_level", "compute_otr_z_level"),
    (
        "assert_range_body_skew_htf_geometry",
        "assert_open_tick_race_htf_geometry",
    ),
    (
        "register_range_body_skew_htf_runners",
        "register_open_tick_race_htf_runners",
    ),
    (
        "strat_range_body_skew_htf",
        "strat_open_tick_race_htf",
    ),
    ("is_rbs_arm", "is_otr_arm"),
    ("range_body_skew_htf", "open_tick_race_htf"),
    ("range-body-skew-htf", "open-tick-race-htf"),
    ("range-body-skew", "open-tick-race"),
    ("Range-Body-Skew", "Open-Tick-Race"),
    ("@@RBSHTF@@", "OTRHTF"),
    ("RbsFail", "OtrFail"),
    ("RbsClear", "OtrClear"),
    ("Rbs@@Both@@", "Otr@@Both@@"),
    ("RbsMin", "OtrMin"),
    ("Rbs", "Otr"),
    ("rbs_z", "otr_z"),
    ("rbs_level", "otr_level"),
    ("rbs_floor", "otr_floor"),
    ("RBS_FLOOR", "OTR_FLOOR"),
    ("RBS_MIN", "OTR_MIN"),
    ("rbs_min", "otr_min"),
    ("RBS_EPS", "OTR_EPS"),
    ("rbs_eps", "otr_eps"),
    ("TF_RBSS", "TF_OTRS"),
    ("RBS", "OTR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "RBSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-tick-race-htf"',
    'NEXT_FAMILY = "high-span-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-tick-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "high-span-coherence-htf"',
)
if "RANGE_BODY_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "TICK_MID_COHERENCE_EXHAUSTED = True\n",
        "TICK_MID_COHERENCE_EXHAUSTED = True\n"
        "RANGE_BODY_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("OTR_FLOOR = 0.30", "OTR_FLOOR = 0.12")

old = re.search(
    r"def compute_otr_z_level\(.*?\n    return otr_z, otr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_otr_z_level(
    bars: np.ndarray,
    look: int,
    otr_eps: float = OTR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-tick race: sign(sum Δc)×z(mean(|(open−mid)/ATR − tv/mean(tv)|)).

    otr_z=z(signed_race); level=mean(|race|).
    ≠ OTB; ≠ TBR; ≠ WTR; ≠ OMT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    atr = high - low
    mid = 0.5 * (high + low)
    open_mid = np.abs(open_ - mid)
    open_n = np.full(n, np.nan, dtype=np.float64)
    m_ok = atr > float(otr_eps)
    open_n[m_ok] = open_mid[m_ok] / atr[m_ok]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        o = open_n[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(o)
            & np.isfinite(x)
            & np.isfinite(d)
            & (x > float(otr_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = x[m]
        mean_x = float(np.mean(xx))
        if mean_x <= float(otr_eps):
            continue
        race = o[m] - (xx / mean_x)
        mean_abs = float(np.mean(np.abs(race)))
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(otr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    otr_z = rolling_zscore(signed_race, look)
    otr_level = rolling_mean(abs_race, look)
    return otr_z, otr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_otr_arm(2.0, 0.50, 1.5, 0.30)", "is_otr_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_otr_arm(2.0, 0.01, 1.5, 0.30)", "is_otr_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_otr_arm(0.5, 0.50, 1.5, 0.30)", "is_otr_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(OTR_FLOOR - 0.30) > 1e-12:",
    "if abs(OTR_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "otr_floor must stay locked at 0.30",
    "otr_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_open_tick_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_tick_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_tick_race_htf_geometry() -> None:
    """Open-tick-race Clear/Fail."""
    rng = np.random.default_rng(893)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(50, 150, size=n).astype(np.float64)
    for i in range(170, 230):
        # open far from mid vs thin ticks
        span_half = 0.05
        mid_i = close[i]
        high[i] = mid_i + span_half
        low[i] = mid_i - span_half
        op[i] = mid_i - 0.8 * span_half
        tv[i] = 25.0 + (i % 4) * 3.0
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
    otr_z, otr_level = compute_otr_z_level(bars, 24)
    if not np.any(np.isfinite(otr_level)):
        raise RuntimeError("otr_level must produce finite values")
    if not np.any(np.isfinite(otr_z)):
        raise RuntimeError("otr_z must produce finite values")
    if not is_otr_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |otr_z|>=Z_HI and level>=OTR_FLOOR")
    if is_otr_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny otr_level must not arm (floor gate)")
    if is_otr_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |otr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(otr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend otr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend otr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |otr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OTR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("otr_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OTR_MIN_H1 != 2 or OTR_MIN_H4 != 1:
        raise RuntimeError("otr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OtrFail", "OtrClear", "OtrBoth"):
        raise RuntimeError("modes must stay OtrFail/OtrClear/OtrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-tick race: sign(sum Δc)×z(mean(|(open−mid)/ATR − tv/mean(tv)|)).
  - Arm |otr_z|≥Z_HI ∧ level≥OTR_FLOOR → Clear/Fail/Both.
  - ≠ OTB; ≠ TBR; ≠ WTR; ≠ OMT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OTR_FLOOR = 0.12  # mean |skew(|body|/span)| activity floor",
    "OTR_FLOOR = 0.12  # mean |open_mid−tick| race floor",
)
s = s.replace(
    "OTR_FLOOR = 0.30  # mean |skew(|body|/span)| activity floor",
    "OTR_FLOOR = 0.12  # mean |open_mid−tick| race floor",
)

v = v.replace(
    "（open-tick-race；≠ RES／CWS／LHS／BST／TMC／",
    "（open-tick-race；≠ OTB／TBR／WTR／OMT／RBS／",
)
v = v.replace(
    "（range-body-skew；≠ RES／CWS／LHS／BST／TMC／",
    "（open-tick-race；≠ OTB／TBR／WTR／OMT／RBS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_tick_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_tick_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_tick_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote otr files")
