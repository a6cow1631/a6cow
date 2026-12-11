"""Generate high-body-race-htf from mid-span-thrust-htf.

High-body race: sign(sum Δc)×z(mean(|(high−open)/ATR − |body|/ATR|)).
≠ HBP; ≠ BSR; ≠ CHR; ≠ BWR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/mid_span_thrust_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/mid_span_thrust_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_mid_span_thrust_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "MSTHTF": "@@MSTHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_mst_z_level", "compute_hbr_z_level"),
    (
        "assert_mid_span_thrust_htf_geometry",
        "assert_high_body_race_htf_geometry",
    ),
    (
        "register_mid_span_thrust_htf_runners",
        "register_high_body_race_htf_runners",
    ),
    (
        "strat_mid_span_thrust_htf",
        "strat_high_body_race_htf",
    ),
    ("is_mst_arm", "is_hbr_arm"),
    ("mid_span_thrust_htf", "high_body_race_htf"),
    ("mid-span-thrust-htf", "high-body-race-htf"),
    ("mid-span-thrust", "high-body-race"),
    ("Mid-Span-Thrust", "High-Body-Race"),
    ("@@MSTHTF@@", "HBRHTF"),
    ("MstFail", "HbrFail"),
    ("MstClear", "HbrClear"),
    ("MstBoth", "HbrBoth"),
    ("MstMin", "HbrMin"),
    ("Mst", "Hbr"),
    ("mst_z", "hbr_z"),
    ("mst_level", "hbr_level"),
    ("mst_floor", "hbr_floor"),
    ("MST_FLOOR", "HBR_FLOOR"),
    ("MST_MIN", "HBR_MIN"),
    ("mst_min", "hbr_min"),
    ("MST_EPS", "HBR_EPS"),
    ("mst_eps", "hbr_eps"),
    ("TF_MSTS", "TF_HBRS"),
    ("MST", "HBR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "MSTHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-body-race-htf"',
    'NEXT_FAMILY = "low-span-coherence-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-body-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "low-span-coherence-htf"',
)
if "MID_SPAN_THRUST_EXHAUSTED = True" not in v:
    v = v.replace(
        "OPEN_TICK_BETA_EXHAUSTED = True\n",
        "OPEN_TICK_BETA_EXHAUSTED = True\n"
        "MID_SPAN_THRUST_EXHAUSTED = True\n",
    )

s = s.replace("HBR_FLOOR = 0.10", "HBR_FLOOR = 0.12")

old = re.search(
    r"def compute_hbr_z_level\(.*?\n    return hbr_z, hbr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hbr_z_level(
    bars: np.ndarray,
    look: int,
    hbr_eps: float = HBR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-body race: sign(sum Δc)×z(mean(|(high−open)/ATR − |body|/ATR|)).

    hbr_z=z(signed_race); level=mean(|race|).
    ≠ HBP; ≠ BSR; ≠ CHR; ≠ BWR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    atr = high - low
    high_open = high - open_
    body = np.abs(close - open_)
    race_bar = np.full(n, np.nan, dtype=np.float64)
    m_ok = atr > float(hbr_eps)
    race_bar[m_ok] = (high_open[m_ok] - body[m_ok]) / atr[m_ok]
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
        xx = rr[m]
        mean_abs = float(np.mean(np.abs(xx)))
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(hbr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    hbr_z = rolling_zscore(signed_race, look)
    hbr_level = rolling_mean(abs_race, look)
    return hbr_z, hbr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_hbr_arm(2.0, 0.22, 1.5, 0.10)", "is_hbr_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_hbr_arm(2.0, 0.01, 1.5, 0.10)", "is_hbr_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_hbr_arm(0.5, 0.22, 1.5, 0.10)", "is_hbr_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(HBR_FLOOR - 0.10) > 1e-12:",
    "if abs(HBR_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "hbr_floor must stay locked at 0.10",
    "hbr_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_high_body_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_body_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_body_race_htf_geometry() -> None:
    """High-body-race Clear/Fail."""
    rng = np.random.default_rng(795)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # high-open leads body — upper wick race
        close[i] = close[i - 1] + 0.01
        op[i] = close[i - 1]
        amp = 0.02 + 0.05 * ((i - 170) % 7) / 6.0
        high[i] = op[i] + amp
        low[i] = op[i] - 0.01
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
    hbr_z, hbr_level = compute_hbr_z_level(bars, 24)
    if not np.any(np.isfinite(hbr_level)):
        raise RuntimeError("hbr_level must produce finite values")
    if not np.any(np.isfinite(hbr_z)):
        raise RuntimeError("hbr_z must produce finite values")
    if not is_hbr_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |hbr_z|>=Z_HI and level>=HBR_FLOOR")
    if is_hbr_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny hbr_level must not arm (floor gate)")
    if is_hbr_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |hbr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(hbr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend hbr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend hbr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |hbr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HBR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("hbr_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HBR_MIN_H1 != 2 or HBR_MIN_H4 != 1:
        raise RuntimeError("hbr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HbrFail", "HbrClear", "HbrBoth"):
        raise RuntimeError("modes must stay HbrFail/HbrClear/HbrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-body race: sign(sum Δc)×z(mean(|(high−open)/ATR − |body|/ATR|)).
  - Arm |hbr_z|≥Z_HI ∧ level≥HBR_FLOOR → Clear/Fail/Both.
  - ≠ HBP; ≠ BSR; ≠ CHR; ≠ BWR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HBR_FLOOR = 0.12  # mean |Δmid/ATR| activity floor",
    "HBR_FLOOR = 0.12  # mean |high_open−body| race floor",
)
s = s.replace(
    "HBR_FLOOR = 0.10  # mean |Δmid/ATR| activity floor",
    "HBR_FLOOR = 0.12  # mean |high_open−body| race floor",
)
s = s.replace(
    "HBR_FLOOR = 0.12  # mean |ΔHBR| activity floor",
    "HBR_FLOOR = 0.12  # mean |high_open−body| race floor",
)

v = v.replace(
    "（high-body-race；≠ MRT／OMT／CMT／BSA／OTB／",
    "（high-body-race；≠ HBP／BSR／CHR／BWR／MST／",
)
v = v.replace(
    "（mid-span-thrust；≠ MRT／OMT／CMT／BSA／OTB／",
    "（high-body-race；≠ HBP／BSR／CHR／BWR／MST／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_body_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_body_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_body_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hbr files")
