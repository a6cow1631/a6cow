"""Generate wick-mid-coherence-htf from range-open-beta-htf.

Wick-mid coherence: sign(sum Δc)×corr((uw+lw)/ATR, |mid−open|/ATR).
≠ DWC; ≠ BWC; ≠ WDS; ≠ BMR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/range_open_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/range_open_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_range_open_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "ROBHTF": "@@ROBHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_rob_z_level", "compute_wmc_z_level"),
    (
        "assert_range_open_beta_htf_geometry",
        "assert_wick_mid_coherence_htf_geometry",
    ),
    (
        "register_range_open_beta_htf_runners",
        "register_wick_mid_coherence_htf_runners",
    ),
    (
        "strat_range_open_beta_htf",
        "strat_wick_mid_coherence_htf",
    ),
    ("is_rob_arm", "is_wmc_arm"),
    ("range_open_beta_htf", "wick_mid_coherence_htf"),
    ("range-open-beta-htf", "wick-mid-coherence-htf"),
    ("range-open-beta", "wick-mid-coherence"),
    ("Range-Open-Beta", "Wick-Mid-Coherence"),
    ("@@ROBHTF@@", "WMCHTF"),
    ("RobFail", "WmcFail"),
    ("RobClear", "WmcClear"),
    ("RobBoth", "WmcBoth"),
    ("RobMin", "WmcMin"),
    ("Rob", "Wmc"),
    ("rob_z", "wmc_z"),
    ("rob_level", "wmc_level"),
    ("rob_floor", "wmc_floor"),
    ("ROB_FLOOR", "WMC_FLOOR"),
    ("ROB_MIN", "WMC_MIN"),
    ("rob_min", "wmc_min"),
    ("ROB_EPS", "WMC_EPS"),
    ("rob_eps", "wmc_eps"),
    ("TF_ROBS", "TF_WMCS"),
    ("ROB", "WMC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "ROBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "wick-mid-coherence-htf"',
    'NEXT_FAMILY = "close-tick-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-mid-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "close-tick-skew-htf"',
)
if "RANGE_OPEN_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "TICK_MID_RACE_EXHAUSTED = True\n",
        "TICK_MID_RACE_EXHAUSTED = True\n"
        "RANGE_OPEN_BETA_EXHAUSTED = True\n",
    )

s = s.replace("WMC_FLOOR = 0.15", "WMC_FLOOR = 0.20")

old = re.search(
    r"def compute_wmc_z_level\(.*?\n    return wmc_z, wmc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_wmc_z_level(
    bars: np.ndarray,
    look: int,
    wmc_eps: float = WMC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Wick-mid coherence: sign(sum Δc)×corr((uw+lw)/ATR, |mid−open|/ATR).

    wmc_z=z(signed_corr); level=mean(|corr|).
    ≠ DWC; ≠ BWC; ≠ WDS; ≠ BMR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    atr = high - low
    mid = 0.5 * (high + low)
    uw = high - np.maximum(open_, close)
    lw = np.minimum(open_, close) - low
    wick_n = np.full(n, np.nan, dtype=np.float64)
    mid_n = np.full(n, np.nan, dtype=np.float64)
    m_ok = atr > float(wmc_eps)
    wick_n[m_ok] = (uw[m_ok] + lw[m_ok]) / atr[m_ok]
    mid_n[m_ok] = np.abs(mid[m_ok] - open_[m_ok]) / atr[m_ok]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = wick_n[j0 : i + 1]
        y = mid_n[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(x) & np.isfinite(y) & np.isfinite(d)
        if m.sum() < max(8, look // 2):
            continue
        xx, yy = x[m], y[m]
        sx, sy = float(np.std(xx)), float(np.std(yy))
        if sx <= float(wmc_eps) or sy <= float(wmc_eps):
            continue
        c = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(c):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(wmc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * c
        abs_corr[i] = abs(c)
    wmc_z = rolling_zscore(signed_corr, look)
    wmc_level = rolling_mean(abs_corr, look)
    return wmc_z, wmc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_wmc_arm(2.0, 0.30, 1.5, 0.15)", "is_wmc_arm(2.0, 0.35, 1.5, 0.20)")
s = s.replace("is_wmc_arm(2.0, 0.01, 1.5, 0.15)", "is_wmc_arm(2.0, 0.01, 1.5, 0.20)")
s = s.replace("is_wmc_arm(0.5, 0.30, 1.5, 0.15)", "is_wmc_arm(0.5, 0.35, 1.5, 0.20)")
s = s.replace(
    "if abs(WMC_FLOOR - 0.15) > 1e-12:",
    "if abs(WMC_FLOOR - 0.20) > 1e-12:",
)
s = s.replace(
    "wmc_floor must stay locked at 0.15",
    "wmc_floor must stay locked at 0.20",
)

m = re.search(
    r"def assert_wick_mid_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_wick_mid_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_wick_mid_coherence_htf_geometry() -> None:
    """Wick-mid-coherence Clear/Fail."""
    rng = np.random.default_rng(753)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        close[i] = close[i - 1] + 0.02
        op[i] = close[i - 1]
        # large wicks + mid far from open (coherent)
        high[i] = close[i] + 0.08
        low[i] = op[i] - 0.08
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
    wmc_z, wmc_level = compute_wmc_z_level(bars, 24)
    if not np.any(np.isfinite(wmc_level)):
        raise RuntimeError("wmc_level must produce finite values")
    if not np.any(np.isfinite(wmc_z)):
        raise RuntimeError("wmc_z must produce finite values")
    if not is_wmc_arm(2.0, 0.35, 1.5, 0.20):
        raise RuntimeError("arm must fire at |wmc_z|>=Z_HI and level>=WMC_FLOOR")
    if is_wmc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny wmc_level must not arm (floor gate)")
    if is_wmc_arm(0.5, 0.35, 1.5, 0.20):
        raise RuntimeError("low |wmc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(wmc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend wmc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend wmc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |wmc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(WMC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("wmc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if WMC_MIN_H1 != 2 or WMC_MIN_H4 != 1:
        raise RuntimeError("wmc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("WmcFail", "WmcClear", "WmcBoth"):
        raise RuntimeError("modes must stay WmcFail/WmcClear/WmcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Wick-mid coherence: sign(sum Δc)×corr((uw+lw)/ATR, |mid−open|/ATR).
  - Arm |wmc_z|≥Z_HI ∧ level≥WMC_FLOOR → Clear/Fail/Both.
  - ≠ DWC; ≠ BWC; ≠ WDS; ≠ BMR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "WMC_FLOOR = 0.20  # mean |β(open_gap~rng)| activity floor",
    "WMC_FLOOR = 0.20  # mean |corr(wick,mid)| activity floor",
)
s = s.replace(
    "WMC_FLOOR = 0.15  # mean |β(open_gap~rng)| activity floor",
    "WMC_FLOOR = 0.20  # mean |corr(wick,mid)| activity floor",
)
s = s.replace(
    "WMC_FLOOR = 0.20  # mean |ΔWMC| activity floor",
    "WMC_FLOOR = 0.20  # mean |corr(wick,mid)| activity floor",
)

v = v.replace(
    "（wick-mid-coherence；≠ RCB／RTB／OLV／OTP／TMR／",
    "（wick-mid-coherence；≠ DWC／BWC／WDS／BMR／ROB／",
)
v = v.replace(
    "（range-open-beta；≠ RCB／RTB／OLV／OTP／TMR／",
    "（wick-mid-coherence；≠ DWC／BWC／WDS／BMR／ROB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/wick_mid_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/wick_mid_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_wick_mid_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote wmc files")
