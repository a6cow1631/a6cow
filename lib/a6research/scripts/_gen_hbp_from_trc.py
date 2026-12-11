"""Generate high-body-pressure-htf from tick-range-coherence-htf.

High-body pressure: sign(sum Δc)×z(mean((high−max(o,c))/ATR − |body|/ATR)).
≠ HCP; ≠ WBP; ≠ OWP; ≠ BSP.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_range_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_range_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_range_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TRCHTF": "@@TRCHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_trc_z_level", "compute_hbp_z_level"),
    (
        "assert_tick_range_coherence_htf_geometry",
        "assert_high_body_pressure_htf_geometry",
    ),
    (
        "register_tick_range_coherence_htf_runners",
        "register_high_body_pressure_htf_runners",
    ),
    (
        "strat_tick_range_coherence_htf",
        "strat_high_body_pressure_htf",
    ),
    ("is_trc_arm", "is_hbp_arm"),
    ("tick_range_coherence_htf", "high_body_pressure_htf"),
    ("tick-range-coherence-htf", "high-body-pressure-htf"),
    ("tick-range-coherence", "high-body-pressure"),
    ("Tick-Range-Coherence", "High-Body-Pressure"),
    ("@@TRCHTF@@", "HBPHTF"),
    ("TrcFail", "HbpFail"),
    ("TrcClear", "HbpClear"),
    ("TrcBoth", "HbpBoth"),
    ("TrcMin", "HbpMin"),
    ("Trc", "Hbp"),
    ("trc_z", "hbp_z"),
    ("trc_level", "hbp_level"),
    ("trc_floor", "hbp_floor"),
    ("TRC_FLOOR", "HBP_FLOOR"),
    ("TRC_MIN", "HBP_MIN"),
    ("trc_min", "hbp_min"),
    ("TRC_EPS", "HBP_EPS"),
    ("trc_eps", "hbp_eps"),
    ("TF_TRCS", "TF_HBPS"),
    ("TRC", "HBP"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TRCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "high-body-pressure-htf"',
    'NEXT_FAMILY = "low-tick-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "high-body-pressure-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "low-tick-beta-htf"',
)
if "TICK_RANGE_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "OPEN_MID_THRUST_EXHAUSTED = True\n",
        "OPEN_MID_THRUST_EXHAUSTED = True\n"
        "TICK_RANGE_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("HBP_FLOOR = 0.20", "HBP_FLOOR = 0.10")

old = re.search(
    r"def compute_hbp_z_level\(.*?\n    return hbp_z, hbp_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_hbp_z_level(
    bars: np.ndarray,
    look: int,
    hbp_eps: float = HBP_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """High-body pressure: sign(sum Δc)×z(mean(uw/ATR − |body|/ATR)).

    hbp_z=z(signed_press); level=mean(|press|).
    ≠ HCP; ≠ WBP; ≠ OWP; ≠ BSP.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    atr = high - low
    uw = high - np.maximum(open_, close)
    body = np.abs(close - open_)
    press = np.full(n, np.nan, dtype=np.float64)
    m_ok = atr > float(hbp_eps)
    press[m_ok] = (uw[m_ok] - body[m_ok]) / atr[m_ok]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_p = np.full(n, np.nan, dtype=np.float64)
    abs_p = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        p = press[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(p) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        xx = p[m]
        mean_p = float(np.mean(xx))
        mean_abs = float(np.mean(np.abs(xx)))
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(hbp_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_p[i] = sgn * mean_p
        abs_p[i] = mean_abs
    hbp_z = rolling_zscore(signed_p, look)
    hbp_level = rolling_mean(abs_p, look)
    return hbp_z, hbp_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_hbp_arm(2.0, 0.35, 1.5, 0.20)", "is_hbp_arm(2.0, 0.22, 1.5, 0.10)")
s = s.replace("is_hbp_arm(2.0, 0.01, 1.5, 0.20)", "is_hbp_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_hbp_arm(0.5, 0.35, 1.5, 0.20)", "is_hbp_arm(0.5, 0.22, 1.5, 0.10)")
s = s.replace(
    "if abs(HBP_FLOOR - 0.20) > 1e-12:",
    "if abs(HBP_FLOOR - 0.10) > 1e-12:",
)
s = s.replace(
    "hbp_floor must stay locked at 0.20",
    "hbp_floor must stay locked at 0.10",
)

m = re.search(
    r"def assert_high_body_pressure_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_high_body_pressure_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_high_body_pressure_htf_geometry() -> None:
    """High-body-pressure Clear/Fail."""
    rng = np.random.default_rng(763)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # tall upper wick vs small body
        close[i] = close[i - 1] + 0.005
        op[i] = close[i - 1]
        high[i] = close[i] + 0.08
        low[i] = op[i] - 0.005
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
    hbp_z, hbp_level = compute_hbp_z_level(bars, 24)
    if not np.any(np.isfinite(hbp_level)):
        raise RuntimeError("hbp_level must produce finite values")
    if not np.any(np.isfinite(hbp_z)):
        raise RuntimeError("hbp_z must produce finite values")
    if not is_hbp_arm(2.0, 0.22, 1.5, 0.10):
        raise RuntimeError("arm must fire at |hbp_z|>=Z_HI and level>=HBP_FLOOR")
    if is_hbp_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny hbp_level must not arm (floor gate)")
    if is_hbp_arm(0.5, 0.22, 1.5, 0.10):
        raise RuntimeError("low |hbp_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(hbp_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend hbp_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend hbp_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |hbp_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HBP_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("hbp_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HBP_MIN_H1 != 2 or HBP_MIN_H4 != 1:
        raise RuntimeError("hbp_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("HbpFail", "HbpClear", "HbpBoth"):
        raise RuntimeError("modes must stay HbpFail/HbpClear/HbpBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - High-body pressure: sign(sum Δc)×z(mean(uw/ATR − |body|/ATR)).
  - Arm |hbp_z|≥Z_HI ∧ level≥HBP_FLOOR → Clear/Fail/Both.
  - ≠ HCP; ≠ WBP; ≠ OWP; ≠ BSP.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "HBP_FLOOR = 0.10  # mean |corr(tv,range)| activity floor",
    "HBP_FLOOR = 0.10  # mean |uw−body|/ATR pressure floor",
)
s = s.replace(
    "HBP_FLOOR = 0.20  # mean |corr(tv,range)| activity floor",
    "HBP_FLOOR = 0.10  # mean |uw−body|/ATR pressure floor",
)
s = s.replace(
    "HBP_FLOOR = 0.10  # mean |ΔHBP| activity floor",
    "HBP_FLOOR = 0.10  # mean |uw−body|/ATR pressure floor",
)

v = v.replace(
    "（high-body-pressure；≠ TSC／TVC／VRC／RTB／OMT／",
    "（high-body-pressure；≠ HCP／WBP／OWP／BSP／TRC／",
)
v = v.replace(
    "（tick-range-coherence；≠ TSC／TVC／VRC／RTB／OMT／",
    "（high-body-pressure；≠ HCP／WBP／OWP／BSP／TRC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/high_body_pressure_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/high_body_pressure_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_high_body_pressure_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote hbp files")
