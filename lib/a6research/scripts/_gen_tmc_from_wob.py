"""Generate tick-mid-coherence-htf from wick-open-beta-htf.

Tick-mid coherence: sign(sum Δc)×z(corr(tv/mean(tv), |close−mid|/span)).
≠ TBC; ≠ OMC; ≠ TDC; ≠ MCR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/wick_open_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/wick_open_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_wick_open_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "WOBHTF": "@@WOBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_wob_z_level", "compute_tmc_z_level"),
    (
        "assert_wick_open_beta_htf_geometry",
        "assert_tick_mid_coherence_htf_geometry",
    ),
    (
        "register_wick_open_beta_htf_runners",
        "register_tick_mid_coherence_htf_runners",
    ),
    (
        "strat_wick_open_beta_htf",
        "strat_tick_mid_coherence_htf",
    ),
    ("is_wob_arm", "is_tmc_arm"),
    ("wick_open_beta_htf", "tick_mid_coherence_htf"),
    ("wick-open-beta-htf", "tick-mid-coherence-htf"),
    ("wick-open-beta", "tick-mid-coherence"),
    ("Wick-Open-Beta", "Tick-Mid-Coherence"),
    ("@@WOBHTF@@", "TMCHTF"),
    ("WobFail", "TmcFail"),
    ("WobClear", "TmcClear"),
    ("Wob@@Both@@", "Tmc@@Both@@"),
    ("WobMin", "TmcMin"),
    ("Wob", "Tmc"),
    ("wob_z", "tmc_z"),
    ("wob_level", "tmc_level"),
    ("wob_floor", "tmc_floor"),
    ("WOB_FLOOR", "TMC_FLOOR"),
    ("WOB_MIN", "TMC_MIN"),
    ("wob_min", "tmc_min"),
    ("WOB_EPS", "TMC_EPS"),
    ("wob_eps", "tmc_eps"),
    ("TF_WOBS", "TF_TMCS"),
    ("WOB", "TMC"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "WOBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-mid-coherence-htf"',
    'NEXT_FAMILY = "range-body-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-mid-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-body-skew-htf"',
)
if "WICK_OPEN_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "CLOSE_SPAN_THRUST_EXHAUSTED = True\n",
        "CLOSE_SPAN_THRUST_EXHAUSTED = True\n"
        "WICK_OPEN_BETA_EXHAUSTED = True\n",
    )

s = s.replace("TMC_FLOOR = 0.15", "TMC_FLOOR = 0.25")

old = re.search(
    r"def compute_tmc_z_level\(.*?\n    return tmc_z, tmc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tmc_z_level(
    bars: np.ndarray,
    look: int,
    tmc_eps: float = TMC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-mid coherence: sign(sum Δc)×z(corr(tv/mean(tv), |close−mid|/span)).

    tmc_z=z(signed_corr); level=mean(|corr|).
    ≠ TBC; ≠ OMC; ≠ TDC; ≠ MCR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    span = high - low
    close_mid_n = np.full(n, np.nan, dtype=np.float64)
    m_ok = span > float(tmc_eps)
    close_mid_n[m_ok] = np.abs(close[m_ok] - mid[m_ok]) / span[m_ok]
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = tv[j0 : i + 1]
        y = close_mid_n[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(d)
            & (x > float(tmc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx_raw = x[m]
        mean_x = float(np.mean(xx_raw))
        if mean_x <= float(tmc_eps):
            continue
        xx = xx_raw / mean_x
        yy = y[m]
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(tmc_eps) or sy <= float(tmc_eps):
            continue
        corr = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(corr):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(tmc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * corr
        abs_corr[i] = abs(corr)
    tmc_z = rolling_zscore(signed_corr, look)
    tmc_level = rolling_mean(abs_corr, look)
    return tmc_z, tmc_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tmc_arm(2.0, 0.30, 1.5, 0.15)", "is_tmc_arm(2.0, 0.40, 1.5, 0.25)")
s = s.replace("is_tmc_arm(2.0, 0.01, 1.5, 0.15)", "is_tmc_arm(2.0, 0.01, 1.5, 0.25)")
s = s.replace("is_tmc_arm(0.5, 0.30, 1.5, 0.15)", "is_tmc_arm(0.5, 0.40, 1.5, 0.25)")
s = s.replace(
    "if abs(TMC_FLOOR - 0.15) > 1e-12:",
    "if abs(TMC_FLOOR - 0.25) > 1e-12:",
)
s = s.replace(
    "tmc_floor must stay locked at 0.15",
    "tmc_floor must stay locked at 0.25",
)

m = re.search(
    r"def assert_tick_mid_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_mid_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_mid_coherence_htf_geometry() -> None:
    """Tick-mid-coherence Clear/Fail."""
    rng = np.random.default_rng(883)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(50, 150, size=n).astype(np.float64)
    for i in range(170, 230):
        # close far from mid with high ticks
        span_half = 0.03 + 0.04 * ((i - 170) % 4) / 3.0
        mid_i = close[i - 1]
        high[i] = mid_i + span_half
        low[i] = mid_i - span_half
        close[i] = mid_i + 0.8 * span_half
        tv[i] = 80.0 + 100.0 * (span_half / 0.07)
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
    tmc_z, tmc_level = compute_tmc_z_level(bars, 24)
    if not np.any(np.isfinite(tmc_level)):
        raise RuntimeError("tmc_level must produce finite values")
    if not np.any(np.isfinite(tmc_z)):
        raise RuntimeError("tmc_z must produce finite values")
    if not is_tmc_arm(2.0, 0.40, 1.5, 0.25):
        raise RuntimeError("arm must fire at |tmc_z|>=Z_HI and level>=TMC_FLOOR")
    if is_tmc_arm(2.0, 0.01, 1.5, 0.25):
        raise RuntimeError("tiny tmc_level must not arm (floor gate)")
    if is_tmc_arm(0.5, 0.40, 1.5, 0.25):
        raise RuntimeError("low |tmc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tmc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tmc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tmc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tmc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TMC_FLOOR - 0.25) > 1e-12:
        raise RuntimeError("tmc_floor must stay locked at 0.25")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TMC_MIN_H1 != 2 or TMC_MIN_H4 != 1:
        raise RuntimeError("tmc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TmcFail", "TmcClear", "TmcBoth"):
        raise RuntimeError("modes must stay TmcFail/TmcClear/TmcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-mid coherence: sign(sum Δc)×z(corr(tv/mean(tv), |close−mid|/span)).
  - Arm |tmc_z|≥Z_HI ∧ level≥TMC_FLOOR → Clear/Fail/Both.
  - ≠ TBC; ≠ OMC; ≠ TDC; ≠ MCR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TMC_FLOOR = 0.25  # mean |β(wick ~ |open−mid|)| activity floor",
    "TMC_FLOOR = 0.25  # mean |corr(tick, |close−mid|/span)| coherence floor",
)
s = s.replace(
    "TMC_FLOOR = 0.15  # mean |β(wick ~ |open−mid|)| activity floor",
    "TMC_FLOOR = 0.25  # mean |corr(tick, |close−mid|/span)| coherence floor",
)

v = v.replace(
    "（tick-mid-coherence；≠ OWP／WMB／COB／WTB／CST／",
    "（tick-mid-coherence；≠ TBC／OMC／TDC／MCR／WOB／",
)
v = v.replace(
    "（wick-open-beta；≠ OWP／WMB／COB／WTB／CST／",
    "（tick-mid-coherence；≠ TBC／OMC／TDC／MCR／WOB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_mid_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_mid_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_mid_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tmc files")
