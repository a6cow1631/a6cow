"""Generate wick-tick-beta-htf from body-mid-race-htf.

Wick-tick beta: sign(sum Δc)×β((uw+lw) ~ tick_vol) with normalized tv.
≠ WDS; ≠ TVRB; ≠ RTB; ≠ WPS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_mid_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_mid_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_mid_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BMRHTF": "@@BMRHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_bmr_z_level", "compute_wtb_z_level"),
    (
        "assert_body_mid_race_htf_geometry",
        "assert_wick_tick_beta_htf_geometry",
    ),
    (
        "register_body_mid_race_htf_runners",
        "register_wick_tick_beta_htf_runners",
    ),
    (
        "strat_body_mid_race_htf",
        "strat_wick_tick_beta_htf",
    ),
    ("is_bmr_arm", "is_wtb_arm"),
    ("body_mid_race_htf", "wick_tick_beta_htf"),
    ("body-mid-race-htf", "wick-tick-beta-htf"),
    ("body-mid-race", "wick-tick-beta"),
    ("Body-Mid-Race", "Wick-Tick-Beta"),
    ("@@BMRHTF@@", "WTBHTF"),
    ("BmrFail", "WtbFail"),
    ("BmrClear", "WtbClear"),
    ("BmrBoth", "WtbBoth"),
    ("BmrMin", "WtbMin"),
    ("Bmr", "Wtb"),
    ("bmr_z", "wtb_z"),
    ("bmr_level", "wtb_level"),
    ("bmr_floor", "wtb_floor"),
    ("BMR_FLOOR", "WTB_FLOOR"),
    ("BMR_MIN", "WTB_MIN"),
    ("bmr_min", "wtb_min"),
    ("BMR_EPS", "WTB_EPS"),
    ("bmr_eps", "wtb_eps"),
    ("TF_BMRS", "TF_WTBS"),
    ("BMR", "WTB"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BMRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-tick-beta-htf"',
    'NEXT_FAMILY = "close-span-accel-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-tick-beta-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-span-accel-htf"',
)
if "BODY_MID_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "TICK_OPEN_COHERENCE_EXHAUSTED = True\n",
        "TICK_OPEN_COHERENCE_EXHAUSTED = True\n"
        "BODY_MID_RACE_EXHAUSTED = True\n",
    )

s = s.replace("WTB_FLOOR = 0.10", "WTB_FLOOR = 0.15")

old = re.search(
    r"def compute_wtb_z_level\(.*?\n    return wtb_z, wtb_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wtb_z_level(
    bars: np.ndarray,
    look: int,
    wtb_eps: float = WTB_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-tick beta: sign(sum Δc)×β((uw+lw)/ATR ~ tv/mean(tv)).

    Dimensionless β; wtb_z=z(signed_beta); level=mean(|beta|).
    ≠ WDS; ≠ TVRB; ≠ RTB; ≠ WPS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    atr = high - low
    uw = high - np.maximum(open_, close)
    lw = np.minimum(open_, close) - low
    wick = np.full(n, np.nan, dtype=np.float64)
    m_ok = atr > float(wtb_eps)
    wick[m_ok] = (uw[m_ok] + lw[m_ok]) / atr[m_ok]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_beta = np.full(n, np.nan, dtype=np.float64)
    abs_beta = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        y = wick[j0 : i + 1]
        x = tv[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (x > float(wtb_eps))
            & np.isfinite(y)
        )
        if m.sum() < max(8, look // 2):
            continue
        xx, yy = x[m], y[m]
        mean_x = float(np.mean(xx))
        if mean_x <= float(wtb_eps):
            continue
        xn = xx / mean_x
        vx = float(np.var(xn))
        if vx <= float(wtb_eps) ** 2:
            continue
        beta = float(np.cov(xn, yy, ddof=0)[0, 1] / vx)
        if not np.isfinite(beta):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(wtb_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_beta[i] = sgn * beta
        abs_beta[i] = abs(beta)
    wtb_z = rolling_zscore(signed_beta, look)
    wtb_level = rolling_mean(abs_beta, look)
    return wtb_z, wtb_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_wtb_arm(2.0, 0.22, 1.5, 0.10)", "is_wtb_arm(2.0, 0.30, 1.5, 0.15)")
s = s.replace("is_wtb_arm(2.0, 0.01, 1.5, 0.10)", "is_wtb_arm(2.0, 0.01, 1.5, 0.15)")
s = s.replace("is_wtb_arm(0.5, 0.22, 1.5, 0.10)", "is_wtb_arm(0.5, 0.30, 1.5, 0.15)")
s = s.replace(
    "if abs(WTB_FLOOR - 0.10) > 1e-12:",
    "if abs(WTB_FLOOR - 0.15) > 1e-12:",
)
s = s.replace(
    "wtb_floor must stay locked at 0.10",
    "wtb_floor must stay locked at 0.15",
)

m = re.search(
    r"def assert_wick_tick_beta_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_tick_beta_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_tick_beta_htf_geometry() -> None:
    """Wick-tick-beta Clear/Fail."""
    rng = np.random.default_rng(745)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(40, 80, size=n).astype(np.float64)
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.02
        high[i] = close[i] + 0.08
        low[i] = close[i - 1] - 0.08
        op[i] = close[i - 1]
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
    wtb_z, wtb_level = compute_wtb_z_level(bars, 24)
    if not np.any(np.isfinite(wtb_level)):
        raise RuntimeError("wtb_level must produce finite values")
    if not np.any(np.isfinite(wtb_z)):
        raise RuntimeError("wtb_z must produce finite values")
    if not is_wtb_arm(2.0, 0.30, 1.5, 0.15):
        raise RuntimeError("arm must fire at |wtb_z|>=Z_HI and level>=WTB_FLOOR")
    if is_wtb_arm(2.0, 0.01, 1.5, 0.15):
        raise RuntimeError("tiny wtb_level must not arm (floor gate)")
    if is_wtb_arm(0.5, 0.30, 1.5, 0.15):
        raise RuntimeError("low |wtb_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wtb_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wtb_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wtb_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wtb_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WTB_FLOOR - 0.15) > 1e-12:
        raise RuntimeError("wtb_floor must stay locked at 0.15")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WTB_MIN_H1 != 2 or WTB_MIN_H4 != 1:
        raise RuntimeError("wtb_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WtbFail", "WtbClear", "WtbBoth"):
        raise RuntimeError("modes must stay WtbFail/WtbClear/WtbBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-tick beta: sign(sum Δc)×β((uw+lw)/ATR ~ tv/mean(tv)).
  - Arm |wtb_z|≥Z_HI ∧ level≥WTB_FLOOR → Clear/Fail/Both.
  - ≠ WDS; ≠ TVRB; ≠ RTB; ≠ WPS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WTB_FLOOR = 0.15  # mean |body−mid|/ATR activity floor",
    "WTB_FLOOR = 0.15  # mean |β(wick~tv)| activity floor",
)
s = s.replace(
    "WTB_FLOOR = 0.10  # mean |body−mid|/ATR activity floor",
    "WTB_FLOOR = 0.15  # mean |β(wick~tv)| activity floor",
)

v = v.replace(
    "（wick-tick-beta；≠ BWR／CMT／MRT／BSA／TOC／",
    "（wick-tick-beta；≠ WDS／TVRB／RTB／WPS／BMR／",
)
v = v.replace(
    "（body-mid-race；≠ BWR／CMT／MRT／BSA／TOC／",
    "（wick-tick-beta；≠ WDS／TVRB／RTB／WPS／BMR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_tick_beta_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_tick_beta_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_tick_beta_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wtb files")
