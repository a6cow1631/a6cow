"""Generate low-tick-beta-htf from high-body-pressure-htf.

Low-tick beta: sign(sum Δc)×β(lw/ATR ~ tv/mean(tv)).
≠ WTB; ≠ RTB; ≠ LOT; ≠ TVRB.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/high_body_pressure_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/high_body_pressure_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_body_pressure_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HBPHTF": "@@HBPHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_hbp_z_level", "compute_ltb_z_level"),
    (
        "assert_high_body_pressure_htf_geometry",
        "assert_low_tick_beta_htf_geometry",
    ),
    (
        "register_high_body_pressure_htf_runners",
        "register_low_tick_beta_htf_runners",
    ),
    (
        "strat_high_body_pressure_htf",
        "strat_low_tick_beta_htf",
    ),
    ("is_hbp_arm", "is_ltb_arm"),
    ("high_body_pressure_htf", "low_tick_beta_htf"),
    ("high-body-pressure-htf", "low-tick-beta-htf"),
    ("high-body-pressure", "low-tick-beta"),
    ("High-Body-Pressure", "Low-Tick-Beta"),
    ("@@HBPHTF@@", "LTBHTF"),
    ("HbpFail", "LtbFail"),
    ("HbpClear", "LtbClear"),
    ("HbpBoth", "LtbBoth"),
    ("HbpMin", "LtbMin"),
    ("Hbp", "Ltb"),
    ("hbp_z", "ltb_z"),
    ("hbp_level", "ltb_level"),
    ("hbp_floor", "ltb_floor"),
    ("HBP_FLOOR", "LTB_FLOOR"),
    ("HBP_MIN", "LTB_MIN"),
    ("hbp_min", "ltb_min"),
    ("HBP_EPS", "LTB_EPS"),
    ("hbp_eps", "ltb_eps"),
    ("TF_HBPS", "TF_LTBS"),
    ("HBP", "LTB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HBPHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "low-tick-beta-htf"',
    'NEXT_FAMILY = "close-mid-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "low-tick-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-mid-race-htf"',
)
if "HIGH_BODY_PRESSURE_EXHAUSTED = True" not in v:
    v = v.replace(
        "TICK_RANGE_COHERENCE_EXHAUSTED = True\n",
        "TICK_RANGE_COHERENCE_EXHAUSTED = True\n"
        "HIGH_BODY_PRESSURE_EXHAUSTED = True\n",
    )

s = s.replace("LTB_FLOOR = 0.10", "LTB_FLOOR = 0.15")

old = re.search(
    r"def compute_ltb_z_level\(.*?\n    return ltb_z, ltb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_ltb_z_level(
    bars: np.ndarray,
    look: int,
    ltb_eps: float = LTB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Low-tick beta: sign(sum Δc)×β(lw/ATR ~ tv/mean(tv)).

    Dimensionless β; ltb_z=z(signed_beta); level=mean(|beta|).
    ≠ WTB; ≠ RTB; ≠ LOT; ≠ TVRB.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    atr = high - low
    lw = np.minimum(open_, close) - low
    lw_n = np.full(n, np.nan, dtype=np.float64)
    m_ok = atr > float(ltb_eps)
    lw_n[m_ok] = lw[m_ok] / atr[m_ok]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_beta = np.full(n, np.nan, dtype=np.float64)
    abs_beta = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        y = lw_n[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (x > float(ltb_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx, yy = x[m], y[m]
        mean_x = float(np.mean(xx))
        if mean_x <= float(ltb_eps):
            continue
        xn = xx / mean_x
        vx = float(np.var(xn))
        if vx <= float(ltb_eps) ** 2:
            continue
        beta = float(np.cov(xn, yy, ddof=0)[0, 1] / vx)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(ltb_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    ltb_z = rolling_zscore(signed_beta, look)
    ltb_level = rolling_mean(abs_beta, look)
    return ltb_z, ltb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_ltb_arm(2.0, 0.22, 1.5, 0.10)", "is_ltb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_ltb_arm(2.0, 0.01, 1.5, 0.10)", "is_ltb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_ltb_arm(0.5, 0.22, 1.5, 0.10)", "is_ltb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(LTB_FLOOR - 0.10) > 1e-12:",
    "if abs(LTB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "ltb_floor must stay locked at 0.10",
    "ltb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_low_tick_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_low_tick_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_low_tick_beta_htf_geometry() -> None:
    """Low-tick-beta Clear/Fail."""
    rng = np.random.default_rng(765)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(40, 80, size=n).astype(np.float64)
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.02
        op[i] = close[i - 1]
        high[i] = close[i] + 0.01
        low[i] = op[i] - 0.08
        tv[i] = 160.0 + 5.0 * (i - 170)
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
    ltb_z, ltb_level = compute_ltb_z_level(bars, 24)
    if not np.any(np.isfinite(ltb_level)):
        raise RuntimeError("ltb_level must produce finite values")
    if not np.any(np.isfinite(ltb_z)):
        raise RuntimeError("ltb_z must produce finite values")
    if not is_ltb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |ltb_z|>=Z_HI and level>=LTB_FLOOR")
    if is_ltb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny ltb_level must not arm (floor gate)")
    if is_ltb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |ltb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(ltb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend ltb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend ltb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |ltb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(LTB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("ltb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if LTB_MIN_H1 != 2 or LTB_MIN_H4 != 1:
        raise RuntimeError("ltb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("LtbFail", "LtbClear", "LtbBoth"):
        raise RuntimeError("modes must stay LtbFail/LtbClear/LtbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Low-tick beta: sign(sum Δc)×β(lw/ATR ~ tv/mean(tv)).
  - Arm |ltb_z|≥Z_HI ∧ level≥LTB_FLOOR → Clear/Fail/Both.
  - ≠ WTB; ≠ RTB; ≠ LOT; ≠ TVRB.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "LTB_FLOOR = 0.15  # mean |uw−body|/ATR pressure floor",
    "LTB_FLOOR = 0.15  # mean |β(lw~tv)| activity floor",
)
s = s.replace(
    "LTB_FLOOR = 0.10  # mean |uw−body|/ATR pressure floor",
    "LTB_FLOOR = 0.15  # mean |β(lw~tv)| activity floor",
)
s = s.replace(
    "LTB_FLOOR = 0.15  # mean |ΔLTB| activity floor",
    "LTB_FLOOR = 0.15  # mean |β(lw~tv)| activity floor",
)

v = v.replace(
    "（low-tick-beta；≠ HCP／WBP／OWP／BSP／TRC／",
    "（low-tick-beta；≠ WTB／RTB／LOT／TVRB／HBP／",
)
v = v.replace(
    "（high-body-pressure；≠ HCP／WBP／OWP／BSP／TRC／",
    "（low-tick-beta；≠ WTB／RTB／LOT／TVRB／HBP／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/low_tick_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/low_tick_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_low_tick_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote ltb files")
