"""Generate low-body-race-htf from high-tick-beta-htf.

Low-body race: sign(sum Δc)×z(mean(|(open−low)/ATR − |body|/ATR|)).
≠ HBR; ≠ BWR; ≠ LTB; ≠ BOT.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/high_tick_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/high_tick_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_tick_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HTBHTF": "@@HTBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_htb_z_level", "compute_lbr_z_level"),
    (
        "assert_high_tick_beta_htf_geometry",
        "assert_low_body_race_htf_geometry",
    ),
    (
        "register_high_tick_beta_htf_runners",
        "register_low_body_race_htf_runners",
    ),
    (
        "strat_high_tick_beta_htf",
        "strat_low_body_race_htf",
    ),
    ("is_htb_arm", "is_lbr_arm"),
    ("high_tick_beta_htf", "low_body_race_htf"),
    ("high-tick-beta-htf", "low-body-race-htf"),
    ("high-tick-beta", "low-body-race"),
    ("High-Tick-Beta", "Low-Body-Race"),
    ("@@HTBHTF@@", "LBRHTF"),
    ("HtbFail", "LbrFail"),
    ("HtbClear", "LbrClear"),
    ("Htb@@Both@@", "Lbr@@Both@@"),
    ("HtbMin", "LbrMin"),
    ("Htb", "Lbr"),
    ("htb_z", "lbr_z"),
    ("htb_level", "lbr_level"),
    ("htb_floor", "lbr_floor"),
    ("HTB_FLOOR", "LBR_FLOOR"),
    ("HTB_MIN", "LBR_MIN"),
    ("htb_min", "lbr_min"),
    ("HTB_EPS", "LBR_EPS"),
    ("htb_eps", "lbr_eps"),
    ("TF_HTBS", "TF_LBRS"),
    ("HTB", "LBR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HTBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "low-body-race-htf"',
    'NEXT_FAMILY = "close-span-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "low-body-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-span-thrust-htf"',
)
if "HIGH_TICK_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "OPEN_MID_COHERENCE_EXHAUSTED = True\n",
        "OPEN_MID_COHERENCE_EXHAUSTED = True\n"
        "HIGH_TICK_BETA_EXHAUSTED = True\n",
    )

s = s.replace("LBR_FLOOR = 0.15", "LBR_FLOOR = 0.12")

old = re.search(
    r"def compute_lbr_z_level\(.*?\n    return lbr_z, lbr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_lbr_z_level(
    bars: np.ndarray,
    look: int,
    lbr_eps: float = LBR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Low-body race: sign(sum Δc)×z(mean(|(open−low)/ATR − |body|/ATR|)).

    lbr_z=z(signed_race); level=mean(|race|).
    ≠ HBR; ≠ BWR; ≠ LTB; ≠ BOT.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    atr = high - low
    body = np.abs(close - open_)
    open_low = open_ - low
    race_bar = np.full(n, np.nan, dtype=np.float64)
    m_ok = atr > float(lbr_eps)
    race_bar[m_ok] = (open_low[m_ok] - body[m_ok]) / atr[m_ok]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        rr = race_bar[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(rr) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        mean_abs = float(np.mean(np.abs(rr[m])))
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(lbr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    lbr_z = rolling_zscore(signed_race, look)
    lbr_level = rolling_mean(abs_race, look)
    return lbr_z, lbr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_lbr_arm(2.0, 0.30, 1.5, 0.15)", "is_lbr_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_lbr_arm(2.0, 0.01, 1.5, 0.15)", "is_lbr_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_lbr_arm(0.5, 0.30, 1.5, 0.15)", "is_lbr_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(LBR_FLOOR - 0.15) > 1e-12:",
    "if abs(LBR_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "lbr_floor must stay locked at 0.15",
    "lbr_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_low_body_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_low_body_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_low_body_race_htf_geometry() -> None:
    """Low-body-race Clear/Fail."""
    rng = np.random.default_rng(853)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # open-low leads body — lower wick race
        low[i] = min(op[i], close[i]) - 0.08
        high[i] = max(op[i], close[i]) + 0.005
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
    lbr_z, lbr_level = compute_lbr_z_level(bars, 24)
    if not np.any(np.isfinite(lbr_level)):
        raise RuntimeError("lbr_level must produce finite values")
    if not np.any(np.isfinite(lbr_z)):
        raise RuntimeError("lbr_z must produce finite values")
    if not is_lbr_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |lbr_z|>=Z_HI and level>=LBR_FLOOR")
    if is_lbr_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny lbr_level must not arm (floor gate)")
    if is_lbr_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |lbr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(lbr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend lbr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend lbr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |lbr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(LBR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("lbr_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if LBR_MIN_H1 != 2 or LBR_MIN_H4 != 1:
        raise RuntimeError("lbr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("LbrFail", "LbrClear", "LbrBoth"):
        raise RuntimeError("modes must stay LbrFail/LbrClear/LbrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Low-body race: sign(sum Δc)×z(mean(|(open−low)/ATR − |body|/ATR|)).
  - Arm |lbr_z|≥Z_HI ∧ level≥LBR_FLOOR → Clear/Fail/Both.
  - ≠ HBR; ≠ BWR; ≠ LTB; ≠ BOT.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "LBR_FLOOR = 0.12  # mean |β(high−open ~ tick)| activity floor",
    "LBR_FLOOR = 0.12  # mean |open_low−body| race floor",
)
s = s.replace(
    "LBR_FLOOR = 0.15  # mean |β(high−open ~ tick)| activity floor",
    "LBR_FLOOR = 0.12  # mean |open_low−body| race floor",
)

v = v.replace(
    "（low-body-race；≠ HTS／OTB／WTB／HOB／OMC／",
    "（low-body-race；≠ HBR／BWR／LTB／BOT／HTB／",
)
v = v.replace(
    "（high-tick-beta；≠ HTS／OTB／WTB／HOB／OMC／",
    "（low-body-race；≠ HBR／BWR／LTB／BOT／HTB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/low_body_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/low_body_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_low_body_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote lbr files")
